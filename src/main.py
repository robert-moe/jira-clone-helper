""" SE2 Jira-Clone Helper Scripts

Usage:
    main.py map
    main.py list_users <PROJECT_KEY>
    main.py report <PROJECT_KEY> --outFile=OUTFILE
    main.py compare_issues --Source=PROJECT_KEY --Dest=PROJECT_KEY
    main.py process_log subtask --logFile=LOGFILE --outFile=OUTFILE

"""

## This is using the Atlassian Python API project instead of raw API calls.
##  https://atlassian-python-api.readthedocs.io/jira.html

## Alternative commercial methods?
## Restore project from backup: https://confluence.atlassian.com/adminjiraserver0814/restoring-a-project-from-backup-1043894329.html
## Project Configurator for Jira: https://marketplace.atlassian.com/apps/1211147/project-configurator-for-jira
## Deep Clone for Jira: https://marketplace.atlassian.com/apps/1218652/deep-clone-for-jira?hosting=cloud&tab=overview&source=community375
## Jiraone: https://github.com/princenyeche/jiraone

from requests import HTTPError
from docopt import docopt

from config import Config
from logger import get_logger
from logprocessor import process_subtask
from map import MapSourceData
from project import Project
from FDJira import FDJira

def main():
    if __name__ == '__main__':

        # Logger Information
        logger = get_logger("jirahelper")

        arguments = docopt(__doc__, version='0.1')
        print(arguments)
        #return

        # Process Logs first since we do not need any Jira Connections established further down the script.
        if arguments["process_log"]:
            if arguments["subtask"] and arguments["--logFile"] and arguments["--outFile"]:
                print("Process Logfile for subtasks.")
                process_subtask(arguments["<logFile>"], arguments["<outFile>"])
                return

        # Build configuration 
        config = Config()

        ## TODO:  Instead of pulling the token from the config file.  We could store it more securely in the credentials manager
        ##        Look into using the keyring library.
        source_jira = FDJira(url=config.source_jira_base_url, token=config.source_jira_readonly_token)
        target_jira = FDJira(url=config.target_jira_base_url, token=config.target_jira_import_token)

        ## Validate URLs and tokens are valid...
        ## TODO: Based on the arguments, such as mapping, there may only need to be 1 valid configuration (i.e. source jira)
        ## Source Jira
        try:
            source_jira.myself()
            logger.info("Successfully authenticated to Source Jira.")
        except HTTPError as error:
            logger.info(f"HTTP Error {error.response.status_code} connecting to Source Jira.")
            logger.info(f"Response: {error.response.text}")
            return
        ## Target Jira
        try:
            target_jira.myself()
            logger.info("Successfully authenticated to Target Jira.")
        except HTTPError as error:
            logger.info(f"HTTP Error {error.response.status_code} connecting to Target Jira.")
            logger.info(f"Response: {error.response.text}")
            return
        
        if arguments["map"]:
            print("Mapping ")
            ###### Build Map Files for entire jira instance ######
            map_source = MapSourceData(Project(arguments["<PROJECT_KEY>"], source_jira))
            map_source.build_source_map_files()
            ## TODO: this needs to be an optional flag to compare
            ## TODO: this also should only accept a 'Project' Type, not the raw Jira Instance.
            map_source.compare_source_map_files(target_jira)
        elif arguments["list_users"]:
            print("Listing users")
            ###### List Users for a project ######
            source_project = Project(arguments["<PROJECT_KEY>"], source_jira)
            source_project.list_users_for_project()
        elif arguments["report"]:
            logger.info("Creating Project Report")
            ###### List Users for a project ######
            source_project = Project(arguments["<PROJECT_KEY>"], source_jira)
            source_project.report(arguments["--outFile"])
        elif arguments["compare_issues"]:
            print("Compare Project Issues")  
             ###### Compare Project Issues ######
            source_project = Project(arguments["--Source"], source_jira)
            dest_project = Project(arguments["--Dest"], target_jira)
            source_project.compare_project_issues(dest_project)

        ###### Misc. ######
        #logger.info("Creating Project")
        #project.create_project()
        #project.delete_project()
             
'''
def excel_test():
    # Test CSV and Excel
    jql="issuetype=Epic AND project IN (AF) ORDER BY key"
    issues = source_jira.jql(jql)
    dict_to_file(issues, "./tmp/issuesearch.json")
    
    csvfile = source_jira.csv(jql)
    """Writes a JSON object to file."""    
    with open('./tmp/csvfile.csv', 'wb') as file:
        file.write(csvfile)

    excelfile = source_jira.excel(jql)
    """Writes a JSON object to file."""    
    with open('./tmp/excelfile.xslx', 'wb') as file:
        file.write(excelfile)
    pass
'''

if __name__ == "__main__":
    main()