import os

from typing import Any, Dict, List, Self, Tuple

from openpyxl import Workbook
from requests import HTTPError

from base_class import BaseClass
from FDJira import FDJira

from utils import (
    adjust_column_width,
    create_file_directory,
    dict_to_file, 
    file_to_dict,
    dict_hash)

class Project(BaseClass):

    def __init__(self, project_key: str, jira: FDJira) -> None:
        super().__init__()
        self.project_key = project_key
        self.jira = jira
        ## TODO: Throw exception if there is an issue querying the project
        self.project = self.jira.get_project(self.project_key)
        self.project_issues = {}

    '''
    def delete_components(self) -> None:
        components = self.jira.get_project_components(self.project_key)   
        if components:
            for component in components:
                print(component)
                self.jira.delete_component(component["id"])
        else:
            print("No Components Found")
    '''
    '''
    def delete_versions(self) -> None:
        versions = self.jira.get_project_versions(self.project_key)
        if versions:
            for version in versions:
                print(version)
                self.jira.delete_version(version['id'])
        else:
            print("No Versions Found")
    '''
    '''
    def delete_project(self) -> None:
        self.delete_components()
        self.delete_versions()
    '''
    '''
    def get_project(self) -> None:
        self.project = self.jira.get_project(self.project_key)
    '''    
    '''
    def create_project(self) -> None:
        # TODO: Update configuration file to store the 'Template' key
        # TODO: Or Pass in the template key as a required parameter to this function along with the name, and PL info....
        self.jira.create_project_from_shared_template(12601, self.project_key, "JADOCS", "matthew.e.benner.civ")
    '''
    '''
    def __write_to_file(self) -> None:
        ## TODO: Move this elsewhere... but for now keep it.
        if self.project:
            dict_to_file(self.project, f"./maps/{self.project_key}/{self.project_key}_project.json")
    '''

    ## TODO: Pass in query to pull only a subset of issues.
    ## TODO: Add option to 'cache' the issues 
    def query_issues(self) -> None:
        ## this function will query jira and pull all issues associated with that project.
        start_at = 0
        query_limit = 250

        project_users_file = f"./maps/{self.project_key}/{self.project_key}_issues.json"
        ## Be Kind to the API and query once, dump to the file, and then test the loop routine from the file instead of the API.
        if not os.path.exists(project_users_file):
            # NO file found. Need to go through the API
            self.logger.info(f"No project file found at: {project_users_file}")
            self.logger.info(f"Querying Jira API for user data...")
            while True:
                #all_issues = self.jira.get_all_project_issues("JAD", limit=10, fields="reporter, creator, watches, worklog")
                #all_issues = self.jira.get_all_project_issues("JAD", limit=10)
                #issue_query = self.jira.jql(f"Project = {project_key} ORDER BY key ASC", start=start_at, limit=query_limit, fields="reporter, creator,watches,worklog")
                issue_query = self.jira.jql(f"Project = {self.project_key} ORDER BY key ASC", start=start_at, limit=query_limit)
                issues = issue_query["issues"]
                if not issues:
                    break
                ## Build the custom dictionary from returned issues
                for issue in issues:
                    self.project_issues[issue["key"]] = {"issue": issue, "hash": dict_hash(issue), "processing": {"attachments": False, "links": False, "worklogs": False}}

                self.logger.debug(f"Fetched {len(issues)} issues starting at {start_at} for project {self.project_key}")
                start_at += len(issues)
            ## write project issues to file.
            dict_to_file(self.project_issues, project_users_file)
            self.logger.info(f"Successfully written project user file written to: {project_users_file}")
        else:
            self.logger.info(f"Project file found at: {project_users_file}")
            self.logger.info(f"Reading project file...")
            self.project_issues = file_to_dict(project_users_file)
            self.logger.info(f"Successfully read project user file: {project_users_file}")
        
        self.logger.info(f"Fetched {len(self.project_issues)} issues total for project {self.project_key}")

    def list_users_for_project(self) -> None:
        ## Debated on putting this in the users module... left it here for now.  We might repurpose this loop
        ##    to scan for other things needed for the migration.
       
        ## Scanning through each issue, it will build a map of users who have interactions with any of the issues.

        ##   - Project Lead
        ##   - Reporter     issue["fields"]["reporter"] = {}
        ##   - Assignee     issue["fields"]["assignee"] = {}
        ##   - Creator      issue["fields"]["creator"] = {}
        ##   - Watchers     issue["watchers"] -> Query self https://jira.fd.army.mil/rest/api/2/issue/JAD-1/watchers -> watchers["key"]
        ##   - Work Logs    issue["worklog"] -> worklog["author"]
        ##
        ##   ? Sprint Activity

        ## Check if project issues have been pulled from Jira.
        if not self.project_issues:
            self.query_issues()

        ## TODO: Query Project to get Project Lead and any other 'user' associations.
        
        ## Scrape user information from issues associated with project..
        self.user_dict = {}
        ## TODO: Implement progress bar or some sort of % indicator vs. printing out each issue key.
        for key, item in self.project_issues.items():
            self.logger.info(f"Scanning Issue {key} for user information....")
            issue = item["issue"]
            ## check reporter
            if issue["fields"]["reporter"]:
                self.__check_user(issue["fields"]["reporter"], "reporter")
                       
            ## check creator
            if issue["fields"]["creator"]:
                self.__check_user(issue["fields"]["creator"], "creator")
                    
            ## check assignee
            if issue["fields"]["assignee"]:
                self.__check_user(issue["fields"]["assignee"], "assignee")

            ## check watchers.
            if issue["fields"]["watches"]["watchCount"] > 0:
                #self.logger.info(f"Query API for {issue["fields"]["watches"]["watchCount"]} watchers for key {issue["key"]}")
                result = self.jira.issue_get_watchers(issue["key"])
                for watcher in result["watchers"]:
                    self.__check_user(watcher, "watcher")
                    
            ## check worklogs
            if issue["fields"]["worklog"]["total"] > 0:
                ## Test case where total is less than maxResults, default to 20
                if issue["fields"]["worklog"]["total"] > issue["fields"]["worklog"]["maxResults"]:
                     ## TODO: Need to query outside of the returned results to get all worklogs for this project.
                    self.logger.info("** TODO: Need to query outside of the returned results to get all worklogs for this project.")
                for worklog in issue["fields"]["worklog"]["worklogs"]:
                    self.__check_user(worklog["author"], "worklog")
                    
        self.logger.info(f"Writing User File")
        dict_to_file(self.user_dict, f"./maps/{self.project_key}/{self.project_key}_users.json")

         ## If Excel option was passed, then write the workbook created to a file.
        #if self.build_excel_file:
        workbook = Workbook()
       
        self.logger.info("Writing users to Excel Worksheet")
        sheet = workbook.create_sheet("Project Users")
        project_headers = ["key",
                        "name", 
                        "email", 
                        "displayName",
                        "count",
                        #"roles",
                        "active"]
        sheet.append(project_headers)
        for key, details in self.user_dict.items():
            sheet.append([key, 
                            details[project_headers[1]], 
                            details[project_headers[2]], 
                            details[project_headers[3]],
                            details[project_headers[4]],
                            #details[project_headers[5]],
                            details[project_headers[5]]
                            ])
        adjust_column_width(sheet)  

        build_excel_filename = f"{self.project_key}_users.xlsx"
        ## Delete initial sheet
        tmpsheet = workbook["Sheet"]
        if tmpsheet:
            workbook.remove(tmpsheet)
        filename = f"./maps/{self.project_key}/{build_excel_filename}"
        create_file_directory(filename)
        self.logger.info("Writing Excel Workbook")
        # TODO: Error handling. Make sure file is not open or write protected.
        workbook.save(filename) 

        self.logger.info(f"Completed Project User Scan")

    def __check_user(self, user_field: Dict[str, Any], user_role: str) -> None:
        user_key = ""
        
        if "key" in user_field:
            user_key = user_field["key"]
        else:
            user_key = user_field["name"]

        if user_key in self.user_dict:
            self.user_dict[user_key]["count"] += 1
            if user_role not in self.user_dict[user_key]["roles"]:
                self.user_dict[user_key]["roles"].append(user_role)
        else:
            email = displayName = ""
            if "emailAddress" in user_field:
                email = user_field["emailAddress"]
            if "displayName" in user_field:
                displayName = user_field["displayName"]
            self.user_dict[user_key] = {"name": user_field["name"], "email": email, "displayName":  displayName, "count": 1, "roles": [user_role], "active": user_field["active"]}

    def get_issue(self, key: str):
        try:
            return self.jira.get_issue(key)
        except Exception as e:
            return None
        
    def compare_project_issues(self, dest_jira: Self) -> None:
        ## This method will compare two projects after import to identfy any differences.  
        ## Should also handle a 'map' to ensure status, issue types, etc. mapped correctly.
        self.dest_jira = dest_jira

        ## Check if Project issues have been pulled from Jira.
        if not self.project_issues:
            self.query_issues()
        
        ## read any map files for translations
        self.customfields_map = file_to_dict("./maps/customfields_map.json")
        self.priority_map = file_to_dict("./maps/priority_map.json")
        self.status_map = file_to_dict("./maps/status_map.json")
        self.issuetypes_map = file_to_dict("./maps/issuetypes_map.json")

        issues_not_equal = []
        for key, item in self.project_issues.items():
            dest_issue = self.dest_jira.get_issue(key)
            if dest_issue:
                is_equal, error_message = self.__compare_issue(item["issue"], dest_issue)
            else:
                is_equal = False
                error_message = {key: [f"Issue {key} was not found in destination."]}
            if not is_equal:
                issues_not_equal.append(error_message)

        dict_to_file(issues_not_equal, f"./maps/{self.project_key}/{self.project_key}_issues_not_equal.json")

    def __compare_issue(self, source_issue: Dict[str, Any], dest_issue: Dict[str, Any]) -> Tuple[bool, Dict[str, List[str]]]:
        is_equal = True
        source_key = source_issue["key"]
        issue_error_list = []

        print(f"Comparing issue {source_key}")
        
        ####### Compare Issue Type #######
        if self.issuetypes_map[source_issue["fields"]["issuetype"]["name"]]:     
            type_equal, error = self.__compare_text_field(self.issuetypes_map[source_issue["fields"]["issuetype"]["name"]]["target_name"], dest_issue["fields"]["issuetype"]["name"])
        else:
            type_equal = False
            error = f'Issue Type {source_issue["fields"]["issuetype"]["name"]} not found in map issuetypes_map.json file'
        if not type_equal:
            is_equal = False
            issue_error_list.append(f"Issue Type mismatch -> {error}")
        
        ####### Compare Priority #######
        if self.priority_map[source_issue["fields"]["priority"]["name"]]:
            priority_equal, error = self.__compare_text_field(self.priority_map[source_issue["fields"]["priority"]["name"]]["target_name"], dest_issue["fields"]["priority"]["name"])
        else:
            priority_equal = False
            error = f'Priorty {source_issue["fields"]["priority"]["name"]} not found in map priority_map.json file'
        if not priority_equal:
            is_equal = False
            issue_error_list.append(f"Priority mismatch -> {error}")

        ####### Status #######
        if self.status_map[source_issue["fields"]["status"]["name"]]:
            status_equal, error = self.__compare_text_field(self.status_map[source_issue["fields"]["status"]["name"]]["target_name"], dest_issue["fields"]["status"]["name"])
        else:
            status_equal = False
            error = f'Status {source_issue["fields"]["status"]["name"]} not found in map status_map.json file'
        if not status_equal:
            is_equal = False
            issue_error_list.append(f"Status mismatch -> {error}")

        ####### Affects Version/s #######
        affect_version_equal, error = self.__compare_versions_multiple(source_issue["fields"]["versions"], dest_issue["fields"]["versions"])
        if not affect_version_equal:
            issue_error_list.append(f"Affects Version/s -> {error}")
            is_equal = False

        ####### Compare Fix Version/s #######
        fix_version_equal, error = self.__compare_versions_multiple(source_issue["fields"]["fixVersions"], dest_issue["fields"]["fixVersions"])
        if not fix_version_equal:
            issue_error_list.append(f"Fix Version/s -> {error}")
            is_equal = False

        ####### Component/s #######
        source_components = source_issue["fields"]["components"]
        dest_components = dest_issue["fields"]["components"]
        ## TODO: Maybe check if the lenght is the same??  For now just make sure that each 'source' version is found in 'destination' version.
        for component in source_components:
            found = [item for item in dest_components if item["name"] == component["name"]]
            if not found:
                is_equal = False
                issue_error_list.append(f"Source Component {component["name"]} not found in destination issue.")

        ####### Compare Resolution #######
        ## TODO: Update to reference resolutions_map.json  // Need to create resolutions.json  
        resolution_equal, error = self.__compare_sub_field(source_issue["fields"]["resolution"], dest_issue["fields"]["resolution"], "name")
        if not resolution_equal:
            issue_error_list.append(f"Resolution mismatch -> {error}")
            is_equal = False

        ####### Compare Assignee #######
        assignee_equal, error = self.__compare_sub_field(source_issue["fields"]["assignee"], dest_issue["fields"]["assignee"], "emailAddress")
        if not assignee_equal:
            issue_error_list.append(f"Assignee mismatch -> {error}")
            is_equal = False

        ####### Compare Reporter #######
        reporter_equal, error = self.__compare_sub_field(source_issue["fields"]["reporter"], dest_issue["fields"]["reporter"], "emailAddress")
        if not reporter_equal:
            issue_error_list.append(f"Reporter mismatch -> {error}")
            is_equal = False

        ####### Compare Labels #######
        source_labels = source_issue["fields"]["labels"]
        dest_labels = dest_issue["fields"]["labels"]
        ## TODO: Maybe check if the lenght is the same??  For now just make sure that each 'source' version is found in 'destination' version.
        for label in source_labels:
            if label not in dest_labels:
                is_equal = False
                issue_error_list.append(f"Label {label} not found in destination issue.")

        ####### Compare Description #######
        description_equal, error = self.__compare_text_field(source_issue["fields"]["description"], dest_issue["fields"]["description"])
        if not description_equal:
            is_equal = False
            issue_error_list.append(f"Description mismatch -> {error}")

        ####### Compare Summary #######
        summary_equal, error = self.__compare_text_field(source_issue["fields"]["summary"], dest_issue["fields"]["summary"])
        if not summary_equal:
            is_equal = False
            issue_error_list.append(f"Summary mismatch -> {error}")

        ####### Compare # of Watchers (Later maybe actual watchers) #######
        ## TODO: Check watchers names, or dive into names only if there is a mismatch to capture what is/isn't there?
        #source_watch_count = source_issue["fields"]["watches"]["watchCount"]
        #dest_watch_count = dest_issue["fields"]["watches"]["watchCount"]
        source_watch_count = self.jira.issue_get_watchers(source_key)["watchCount"]
        dest_watch_count= self.dest_jira.jira.issue_get_watchers(source_key)["watchCount"]
        #print(source_watch_count)
        if(source_watch_count != dest_watch_count):
            is_equal = False
            issue_error_list.append(f"Watch Count mismatch -> Source={source_watch_count} / Dest={dest_watch_count}")

        ####### Comments #######
        ## Checking comment data will prove to be difficult because the author, date, etc. will be always be different.
        source_comment_count = source_issue["fields"]["comment"]["total"]
        dest_comment_count = dest_issue["fields"]["comment"]["total"]
        if(source_comment_count != dest_comment_count):
            is_equal = False
            issue_error_list.append(f"Comment Count mismatch -> Source={source_watch_count} / Dest={dest_watch_count}")

        ####### Attachments #######
        attachments_equal, error = self.__compare_attachments(source_issue["fields"]["attachment"], dest_issue["fields"]["attachment"])
        if not attachments_equal:
            is_equal = False
            issue_error_list.append(f"Attachments mismatch -> {error}")
        
        ####### Compare # of Worklogs #######
        ## Checking worklog data will prove to be difficult because the author, date, etc. will be always be different.
        source_worklog_count = source_issue["fields"]["worklog"]["total"]
        dest_worklog_count = dest_issue["fields"]["worklog"]["total"]
        if(source_worklog_count != dest_worklog_count):
            is_equal = False
            issue_error_list.append(f"Worklog Count mismatch -> Source={source_worklog_count} / Dest={dest_worklog_count}")

        ####### Parent #######
        parents_equal, error = self.__compare_sub_field(source_issue["fields"].get("parent"), dest_issue["fields"].get("parent"), "key")
        if not parents_equal:
            is_equal = False
            issue_error_list.append(f"Parents mismatch -> {error}")

        ####### Epic #######
        ## TODO: Implement method to verify Epic Links
        
        ####### Links #######
        source_issue_links = source_issue["fields"]["issuelinks"]
        dest_issue_links = dest_issue["fields"]["issuelinks"]
        ## Start with just counting the # of links to see if they match.
        source_issue_link_count = len(source_issue_links)
        dest_issue_link_count = len(dest_issue_links)
        if source_issue_link_count != dest_issue_link_count:
            is_equal = False
            issue_error_list.append(f"Issue Link Count mismatch -> Source={source_issue_link_count} / Dest={dest_issue_link_count}")
        ## TODO: Implement a deeper comparison of link type, location, etc..

        ####### Custom Fields #######
        ## TODO: Make this an external configuration file or part of the config.py.  That way it is not hardcoded in the script itself.
        customfield_list = ["Acceptance Criteria", 
                            "Definition of Done", 
                            #"Target Version/s", 
                            #"CM Number", 
                            "Operational Description",
                            "CCB History",
                            "CM Source",
                            "CCB Version",
                            #"Platform",
                            #"Work Package",
                            #"TAR Number"
                            ]

        for customfield in customfield_list:
            customfield_equal, error = self.__compare_custom_field(customfield, source_issue, dest_issue)
            if not customfield_equal:
                issue_error_list.append(error)
                is_equal = False
        
        return is_equal, {source_key: issue_error_list} 
    
    def __compare_custom_field(self, custom_field_name: str, source_issue: Dict[str, Any] , dest_issue: Dict[str, Any]) -> Tuple[bool, str]:
        ## Checking custom field based on mapping customfields_map.json file
        if not custom_field_name in self.customfields_map:
            message = f"Custom Field -> ERROR: Custom field {custom_field_name} not found in the custom field map file."
            ## Think about exiting all together??
            return False, message

        ## Grab custom field information
        customfield_map = self.customfields_map[custom_field_name]

        ## Verify target id mapping exists
        if not customfield_map["target_id"]:
            message = f"Custom Field -> ERROR: No mapping found for {custom_field_name} for destination instance."
            return False, message
        
        ## Determine field type and how to compare
        match customfield_map["source_type"]:
            case "Version Picker (multiple versions)":
                equal, error = self.__compare_versions_multiple(source_issue["fields"][customfield_map["source_id"]], dest_issue["fields"][customfield_map["target_id"]])
                if not equal:
                    message = f"Custom Field {custom_field_name} mismatch -> {error}"
                    return False, message
            case "Version Picker (single version)":
                equal, error = self.__compare_sub_field(source_issue["fields"][customfield_map["source_id"]], dest_issue["fields"][customfield_map["target_id"]], "name")
                if not equal:
                    message = f"Custom Field {custom_field_name} mismatch -> {error}"
                    return False, message
            case _:
                if customfield_map["source_id"] in source_issue["fields"]:
                    equal, error = self.__compare_text_field(source_issue["fields"][customfield_map["source_id"]], dest_issue["fields"][customfield_map["target_id"]])
                    if not equal:
                        message = f"Custom Field {custom_field_name} mismatch -> {error}"
                        return False, message
        return True, ""

    def __compare_text_field(self, source_text: str, dest_text: str) -> Tuple[bool, str]:
        if source_text:
            source_text = source_text.strip()
        if dest_text:
            dest_text = dest_text.strip()
        if(source_text != dest_text):
            return False, f"Source={source_text} / Dest={dest_text}"
        elif source_text and not dest_text:
            return False, f"Source={source_text} / Dest={None}"
        elif not source_text and dest_text: 
            return False, f"Source={None} / Dest={dest_text}"
        return True, ""

    def __compare_sub_field(self, source_field: Dict[str, Any], dest_field: Dict[str, Any], sub_field: str) -> Tuple[bool, str]:
        if source_field and dest_field:
            source_field_name = source_field[sub_field]
            dest_field_name = dest_field[sub_field]
            if(source_field_name != dest_field_name):
                return False, f"Source={source_field_name} / Dest={dest_field_name}"
        elif (not source_field and dest_field):
            dest_field_name = dest_field[sub_field]
            return False, f"Source={None} / Dest={dest_field_name}"
        elif (source_field and not dest_field):
            source_field_name = source_field[sub_field]
            return False, f"Source={source_field_name} / Dest={None}"
        return True, ""
    
    def __compare_versions_multiple(self, source_versions: List[Dict[str, Any]], dest_versions: List[Dict[str, Any]]) -> Tuple[bool, str]:
        ## TODO: Maybe check if the length is the same??  For now just make sure that each 'source' version is found in 'destination' version.
        compare = True
        error = ""         
        
        if dest_versions and not source_versions:
            error = "Destination contains version information, but no source versions found."
            return False, error

        if source_versions:
            if not dest_versions:
                error = "Source contains version information, but no destionation versions found."
                return False, error
            for version in source_versions:
                if not [item for item in dest_versions if item["name"] == version["name"]]:
                    compare = False
                    error += f"{version["name"]} not found in destination issue. "
        return compare, error
    
    '''
    def __compare_parents(self, source_parent, dest_parent) -> Tuple[bool, str]:
        if not source_parent and not dest_parent:
            return True, ""
        elif source_parent and not dest_parent:
            return False, f"Source={source_parent["key"]} / Dest={None}"
        elif not source_parent and dest_parent: 
            return False, f"Source={None} / Dest={dest_parent["key"]}"
        elif(source_parent["key"] != dest_parent["key"]):
            return False, f"Source={source_parent["key"]} / Dest={dest_parent["key"]}"
        return True, ""
    '''   

    def __compare_attachments(self, source_attachments: List[Any], dest_attachments: List[Any]) -> Tuple[bool, str]:
        compare = True
        error = ""         
        
        if dest_attachments and not source_attachments:
            error = "Destination contains attachments, but no source attachments found."
            return False, error

        if source_attachments:
            if not dest_attachments:
                error = "Source contains attachments, but no destination attachments found."
                return False, error
            for attachment in source_attachments:
                if not [item for item in dest_attachments if item["filename"] == attachment["filename"]]:
                    compare = False
                    error += f"{attachment["filename"]} not found in destination issue. "
        return compare, error

    def report(self, project_details_file: str) -> None:
        ## This method will query the project and try to scrape all the unique details for that project.
        ## This should help in determining what items need to be address in the migration.
        ## This will not be used in the actual migration.  This is intended to be a tool to help with the map files.
        ## This will also give me an idea of what method calls are available / not available to retrieve
        ## project and issue-related data...

        ## Project Object contains
        """
            - Project Name / Key
            - Project Lead
            - Project Description
            - Project Avatar
            - List of Issue Types
            - List of Components
            - List of Versions
            - List of Roles
        """
        #project_details_file = f"./maps/{self.project_key}/{self.project_key}_project_details.txt"
        create_file_directory(project_details_file)
        with open(project_details_file, "w") as file:
            print(f"=========== {self.project["name"]} Project Details ===========", file=file)
            print(f'ID:             {self.project["id"] if "id" in self.project else ""}', file=file)
            print(f'Name:           {self.project["name"] if "name" in self.project else ""}', file=file)
            print(f'Key:            {self.project["key"] if "key" in self.project else ""}', file=file)
            print(f'URL:            {self.project["url"] if "url" in self.project else ""}', file=file)
            print(f'Type:           {self.project["projectTypeKey"] if "projectTypeKey" in self.project else ""}', file=file)      ## Maybe need to expand??  "projectTypeKey": "software",
            print(f'Category:       {self.project["projectCategory"]["name"] if "projectCategory" in self.project else ""}', file=file)      
        #  file.write(f'Project Avatar: {self.project["url"]}')               ## A collection of avatarURLs
            print(f'Description:    {self.project["description"] if "description" in self.project else ""}', file=file)
            print(f'Archived:       {self.project["archived"] if "archived" in self.project else ""}', file=file)
            # print(f'Project Preferences:')
            id_text = "ID"
            name = "Name"
            description = "Description"
            print("", file=file)
            
            print("------------ Issue Types ------------", file=file)
            print(f'{id_text:<6} | {name:<15} | {description}', file=file)
            print('-------------------------------------', file=file)
            for issue_type in self.project["issueTypes"]:
                print(f'{issue_type["id"]:<6} | {issue_type["name"]:<15} | {issue_type["description"] if "description" in issue_type else ""}', file=file)
            print("", file=file)
        
            print("------------- Components ------------", file=file)
            print(f'{id_text:<6} | {name:<15} | {description}', file=file)
            print('-------------------------------------', file=file)
            for component in self.project["components"]:
                print(f'{component["id"]:<6} | {component["name"]:<15} | {component["description"] if "description" in component else ""}', file=file)   
            print("", file=file)
            
            print("-------------- Versions -------------", file=file)
            print(f'{id_text:<6} | {name:<20} | {description}', file=file)
            print('-------------------------------------', file=file)
            for version in self.project["versions"]:
                print(f'{version["id"]:<6} | {version["name"]:<20} | {version["description"] if "description" in version else ""}', file=file)  
            print("", file=file)
        
            print("-------------- Roles -------------", file=file)
            for role in self.project["roles"]:
                print(role, file=file)   
            print("", file=file)
            
            try:
                ## Workflow Scheme
                workflow_scheme = self.jira.get_project_workflow_scheme(self.project_key)
                print("-------------- Workflow Scheme -------------", file=file)
                print(f'ID:             {workflow_scheme["id"]}', file=file)
                print(f'Name:           {workflow_scheme["name"]}', file=file)
                print(f'Description:    {workflow_scheme["description"] if "description" in workflow_scheme else ""}', file=file)
                print("", file=file)
            except HTTPError as error: 
                self.logger.error(f"HTTP Error {error.response.status_code} connecting to Target Jira.")
                self.logger.error(f"Response: {error.response.text}")

            ## Screen Schemes
            ## Jira Server if still using V2 REST API compared to Cloud which is using V3. Only Cloud has the ability to touch those endpoints.
            ## No REST API for Screen Schemes...

            ## Workflow Schemes
            ## Jira Server if still using V2 REST API compared to Cloud which is using V3. Only Cloud has the ability to touch those endpoints.
            ## No REST API for Workflow Schemes...

            ## Issue Security Scheme
            ## TODO: Need to handle when there is no Issue Security Scheme associated with this project.
            ## currently it just raises an HTTPError exception
            #issuesecurityscheme = self.jira.get_project_issue_security_scheme(self.projectkey)
            #print(issue_security_scheme)
            #print("-------------- Issue Security Scheme -------------")
            #print(f'ID:             {issue_security_scheme["id"]}')
            #print(f'Name:           {issue_security_scheme["name"]}')
            #print(f'Description:    {issue_security_scheme["description"]}')
            
            ## Notification Scheme
            try:
                notification_scheme = self.jira.get_project_notification_scheme(self.project_key)
                print("-------------- Notification Scheme -------------", file=file)
                print(f'ID:             {notification_scheme["id"]}', file=file)
                print(f'Name:           {notification_scheme["name"]}', file=file)
                print(f'Description:    {notification_scheme["description"] if "description" in notification_scheme else ""}', file=file)
                print("", file=file)
            except HTTPError as error: 
                self.logger.error(f"HTTP Error {error.response.status_code} connecting to Target Jira.")
                self.logger.error(f"Response: {error.response.text}")

            ## Permission Scheme
            try:
                permission_scheme = self.jira.get_project_permission_scheme(self.project_key)
                print("-------------- Permission Scheme -------------", file=file)
                print(f'ID:             {permission_scheme["id"]}', file=file)
                print(f'Name:           {permission_scheme["name"]}', file=file)
                print(f'Description:    {permission_scheme["description"] if "description" in permission_scheme else ""}', file=file)
                print("", file=file)
            except HTTPError as error: 
                self.logger.error(f"HTTP Error {error.response.status_code} connecting to Target Jira.")
                self.logger.error(f"Response: {error.response.text}")

            ## Priority Scheme
            try:
                priority_scheme = self.jira.get_priority_scheme_of_project(self.project_key)
                print("-------------- Priority Scheme -------------", file=file)
                print(f'ID:             {priority_scheme["id"]}', file=file)
                print(f'Name:           {priority_scheme["name"]}', file=file)
                print(f'Description:    {priority_scheme["description"] if "description" in priority_scheme else ""}', file=file)
                print("", file=file)
                print("-------------- Priorities -------------", file=file)
                print(f'{id_text:<6} | {name:<15} | {description}', file=file)
                print('---------------------------------------', file=file)
                for priorityId in priority_scheme["optionIds"]:
                    priority = self.jira.get_priority_by_id(priorityId)
                    print(f'{priority["id"]:<6} | {priority["name"]:<15} | {priority["description"] if "description" in priority else ""}', file=file)  
                print("", file=file)
            except HTTPError as error: 
                self.logger.error(f"HTTP Error {error.response.status_code} connecting to Target Jira.")
                self.logger.error(f"Response: {error.response.text}")


