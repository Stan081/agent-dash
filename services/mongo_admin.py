from mongodbatlas import AdminAPI
from dotenv import load_dotenv

load_dotenv()

# Replace with your API keys
api_key = os.getenv("MONGO_PUBLIC_KEY")
private_key = os.getenv("MONGO_PRIVATE_KEY")
project_id = os.getenv("MONGO_PROJECT_ID")  # Replace with your project ID

# admin_api = AdminAPI(api_key, private_key, project_id)

class AdminAccess:
    def __init__(self, api_key: str, private_key: str, project_id: str):
        self.admin_api = AdminAPI(api_key, private_key, project_id)

    def get_projects(self):
        return self.admin_api.get_projects()

    def create_cluster(self, cluster_config):
        return self.admin_api.create_cluster(cluster_config)
    
    def get_projects(self):
        try:
            projects = self.admin_api.get_projects()
            for project in projects:
                print(f"Project Name: {project['name']}, ID: {project['id']}")
        except Exception as e:
            print(f"An error occurred: {e}")

# Example: Get all projects in the organization


# Example: Create a new cluster
# Requires proper configuration for the cluster creation body
# cluster_config = {
#     "name": "my-new-cluster",
#     "providerSettings": {
#         "instanceSizeName": "M10",
#         "regionName": "US_EAST_1"
#     }
# }
#
# try:
#     new_cluster = admin_api.create_cluster(cluster_config)
#     print(f"New cluster created: {new_cluster['id']}")
# except Exception as e:
#     print(f"Error creating cluster: {e}")
