## rename this file to config.py and update the values below

class Config:
    def __init__(self):
        self.source_jira_base_url = "https://source.jira.instnace.com"
        self.source_jira_token = "MySuperSecretKey"

        self.target_jira_base_url = "https://target.jira.instnace.com"
        self.target_jira_token = "MyOtherSuperSecretKey"

        ## A list of projects to be imported using this script.
        self.import_project_keys = []