###########Create Cluster;

from botocore.exceptions import ClientError
import boto3
import configparser
import json
import pandas as pd
import s3fs
from time import sleep


########CreateIAMrole and AttachPolicy

def create_role(iam, DWH_IAM_ROLE_NAME):
    try:
        print("1.1 Creating a new IAM Role")
        dwhRole = iam.create_role(
            Path='/',
            RoleName=DWH_IAM_ROLE_NAME,
            Description="Allows Redshift clusters to call AWS services on your behalf.",
            AssumeRolePolicyDocument=json.dumps({
                'Version': '2012-10-17',
                'Statement': [{
                    'Effect': 'Allow',
                    'Principal': {'Service': 'redshift.amazonaws.com'},
                    'Action': 'sts:AssumeRole'
                }]
            })
        )
        return dwhRole
    except Exception as e:
        print("Error creating role:", e)


def attach_policy(iam, DWH_IAM_ROLE_NAME):
    print("1.2 Attaching Policy")
    iam.attach_role_policy(
        RoleName=DWH_IAM_ROLE_NAME,
        PolicyArn="arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
    )['ResponseMetadata']['HTTPStatusCode']

    print("1.3 Get the IAM role ARN")
    roleArn = iam.get_role(RoleName=DWH_IAM_ROLE_NAME)['Role']['Arn']
    print(roleArn)
    return roleArn


##########create Redshift Cluster

def create_cluster(redshift, roleArn):
    try:
        print("2.1 Creating Redshift Cluster")
        response = redshift.create_cluster(
            # Hardware
            ClusterType=DWH_CLUSTER_TYPE,
            NodeType=DWH_NODE_TYPE,
            NumberOfNodes=int(DWH_NUM_NODES),

            # Identifiers & Credentials
            DBName=DWH_DB,
            ClusterIdentifier=DWH_CLUSTER_IDENTIFIER,
            MasterUsername=DWH_DB_USER,
            MasterUserPassword=DWH_DB_PASSWORD,

            # IAM Role
            IamRoles=[roleArn]
        )
    except Exception as e:
        print("Error creating cluster:", e)
        return None

    print(f"Waiting for cluster '{DWH_CLUSTER_IDENTIFIER}' to be created... (this may take a few minutes)")
    is_created = False

    while not is_created:
        sleep(10)
        try:
            props = redshift.describe_clusters(ClusterIdentifier=DWH_CLUSTER_IDENTIFIER)['Clusters'][0]
            is_created = props['ClusterStatus'] == 'available'
        except Exception as err:
            print("Waiting...", err)

    print(f"Cluster '{DWH_CLUSTER_IDENTIFIER}' is available.")
    return props




def prettyRedshiftProps(props):
    pd.set_option('display.max_colwidth', 200)
    keysToShow = ["ClusterIdentifier", "NodeType", "ClusterStatus", "MasterUsername", "DBName", "Endpoint", "NumberOfNodes", 'VpcId']
    x = [(k, v) for k, v in props.items() if k in keysToShow]
    return pd.DataFrame(data=x, columns=["Key", "Value"])


############create VPC

def access_cluster(ec2, myClusterProps, DWH_PORT):
    try:
        vpc = ec2.Vpc(id=myClusterProps['VpcId'])
        defaultSg = list(vpc.security_groups.all())[0]
        print(f"Using Security Group: {defaultSg.group_name}")

        port = int(DWH_PORT)

        # Check if the ingress rule already exists
        rule_exists = any(
            perm.get('IpProtocol') == 'tcp' and
            perm.get('FromPort') == port and
            perm.get('ToPort') == port and
            any(ip['CidrIp'] == '0.0.0.0/0' for ip in perm.get('IpRanges', []))
            for perm in defaultSg.ip_permissions
        )

        if not rule_exists:
            defaultSg.authorize_ingress(
                GroupName=defaultSg.group_name,
                CidrIp='0.0.0.0/0',
                IpProtocol='TCP',
                FromPort=port,
                ToPort=port
            )
            print("VPC access rule authorized.")
        else:
            print("VPC access rule already exists. Skipping authorization.")

    except Exception as e:
        print("Error authorizing VPC access:", e)


#######main function

def main():
    print("Parsing config file...")

    config = configparser.ConfigParser()
    config.read_file(open('dwh.cfg'))

    # AWS Credentials
    AWS_KEY    = config.get('AWS', 'KEY')
    AWS_SECRET = config.get('AWS', 'SECRET')

    # DWH Config
    global DWH_CLUSTER_TYPE, DWH_NUM_NODES, DWH_NODE_TYPE
    global DWH_CLUSTER_IDENTIFIER, DWH_DB, DWH_DB_USER, DWH_DB_PASSWORD
    global DWH_PORT, DWH_IAM_ROLE_NAME

    DWH_CLUSTER_TYPE       = config.get("DWH", "DWH_CLUSTER_TYPE")
    DWH_NUM_NODES          = config.get("DWH", "DWH_NUM_NODES")
    DWH_NODE_TYPE          = config.get("DWH", "DWH_NODE_TYPE")
    DWH_CLUSTER_IDENTIFIER = config.get("DWH", "DWH_CLUSTER_IDENTIFIER")
    DWH_DB                 = config.get("DWH", "DWH_DB")
    DWH_DB_USER            = config.get("DWH", "DWH_DB_USER")
    DWH_DB_PASSWORD        = config.get("DWH", "DWH_DB_PASSWORD")
    DWH_PORT               = config.get("DWH", "DWH_PORT")
    DWH_IAM_ROLE_NAME      = config.get("DWH", "DWH_IAM_ROLE_NAME")

    # Display Config Summary
    df = pd.DataFrame({
        "Param": [
            "DWH_CLUSTER_TYPE", "DWH_NUM_NODES", "DWH_NODE_TYPE",
            "DWH_CLUSTER_IDENTIFIER", "DWH_DB", "DWH_DB_USER",
            "DWH_DB_PASSWORD", "DWH_PORT", "DWH_IAM_ROLE_NAME"
        ],
        "Value": [
            DWH_CLUSTER_TYPE, DWH_NUM_NODES, DWH_NODE_TYPE,
            DWH_CLUSTER_IDENTIFIER, DWH_DB, DWH_DB_USER,
            DWH_DB_PASSWORD, DWH_PORT, DWH_IAM_ROLE_NAME
        ]
    })
    print(df)

    # Initialize AWS Clients
    print("Initializing AWS clients...")
    ec2 = boto3.resource(
        'ec2',
        region_name='us-west-2',
        aws_access_key_id=AWS_KEY,
        aws_secret_access_key=AWS_SECRET
    )

    s3 = boto3.resource(
        's3',
        region_name='us-west-2',
        aws_access_key_id=AWS_KEY,
        aws_secret_access_key=AWS_SECRET
    )

    iam = boto3.client(
        'iam',
        region_name='us-west-2',
        aws_access_key_id=AWS_KEY,
        aws_secret_access_key=AWS_SECRET
    )

    redshift = boto3.client(
        'redshift',
        region_name='us-west-2',
        aws_access_key_id=AWS_KEY,
        aws_secret_access_key=AWS_SECRET
    )

    # Create IAM Role and Attach Policy
    dwhRole = create_role(iam, DWH_IAM_ROLE_NAME)
    roleArn = attach_policy(iam, DWH_IAM_ROLE_NAME)

    # Create Redshift Cluster
    myClusterProps = create_cluster(redshift, roleArn)

    # Print Cluster Details & Update Config File
    if myClusterProps:
        print(prettyRedshiftProps(myClusterProps))

        DWH_ENDPOINT = myClusterProps['Endpoint']['Address']
        DWH_ROLE_ARN = myClusterProps['IamRoles'][0]['IamRoleArn']

        print("DWH_ENDPOINT :: ", DWH_ENDPOINT)
        print("DWH_ROLE_ARN :: ", DWH_ROLE_ARN)

        config.set('CLUSTER', 'host', str(DWH_ENDPOINT))
        config.set('IAM_ROLE', 'arn', DWH_ROLE_ARN)

        with open('dwh.cfg', 'w') as configfile:
            config.write(configfile)

        print("--> config file 'dwh.cfg' updated with new endpoint and ARN")

        # Open VPC access
        access_cluster(ec2, myClusterProps, DWH_PORT)


# Run the script
if __name__ == "__main__":
    main()