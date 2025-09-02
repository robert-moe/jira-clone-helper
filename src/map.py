from typing import Any, Dict, List, Optional
from openpyxl import Workbook

from base_class import BaseClass
from project import Project
from utils import (read_csv_with_header, 
                   dict_to_file, 
                   create_file_directory, 
                   adjust_column_width, 
                   file_to_dict)
from FDJira import FDJira

class MapSourceData(BaseClass):
    def __init__(self, project: Project, 
                 build_mapping_json: Optional[bool] = True, 
                 build_excel_file: Optional[bool] = True,
                 build_excel_filename: Optional[str] = "JiraData.xlsx") -> None:
        super().__init__()
        
        self.project = project
        self.build_mapping_json = build_mapping_json
        self.build_excel_file = build_excel_file
        self.workbook = Workbook()
        self.build_excel_filename = build_excel_filename
        self.root_mapping_directory = "./maps" 
        self.customfields_map = {}

    def get_source_users(self) -> List[dict]:
        ## Starting with Jira 10.0 there is a limiation with the number of results the user endpoint
        ## will return.  Currently only 100 users will return, regardless of pagination.  
        ## Workaround:  Pull a csv list of users directly from the source Jira DB and ingest that. 
        self.logger.info("Fetching users from source Jira Instance.")
        fd_jira_users = read_csv_with_header("./data/user/cwd_users.csv")
        #new_csv_data = []
        #for row in csv_data:
        #    new_entry = {'user_name': row["lower_user_name"],
        #                    'first_name': row['first_name'],
        #                    'last_name': row['last_name'],
        #                    'email': row['lower_email_address'],
        #                    'active': row['active']}
        #    new_csv_data.append(new_entry)
        #dict_to_csv(new_csv_data, "./data/new_user_list.csv")
        return fd_jira_users
    
    def build_workflow_mapping(self, source_workflows) -> Dict[str, dict]:
        # https://jira.fd.army.mil/rest/api/2/workflow
        ## THIS FUNCTION IS INCOMPLETE. Need to update the source and target schema.
        source_workflows_dict = {}
        for workflow in source_workflows:
            source_workflows_dict[workflow["id"]] = {
                "source_name": workflow["name"], 
                "source_description": workflow["description"], 
                "target_id": "",
                "target_name": "",
                "target_description": ""
            } 
        return source_workflows_dict
    
    def build_user_data(self) -> None:
        user_headers = ["lower_user_name", 
                        "lower_email_address", 
                        "active", 
                        "target_user_name"]
        source_users = self.get_source_users()
        source_users_dict = {}
        for user in source_users:
            source_users_dict[user[user_headers[0]]] = {
                user_headers[1]: user['lower_email_address'],
                user_headers[2]: user['active'],
                user_headers[3]: user['lower_user_name']
            }
        if self.build_mapping_json:
            self.logger.info("Writing users to JSON User Map File")
            dict_to_file(dict(sorted(source_users_dict.items())), f"{self.root_mapping_directory}/user_map.json")
        if self.build_excel_file:
            self.logger.info("Writing users to Excel Worksheet")
            sheet = self.workbook.create_sheet("Users")
            sheet.append(user_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in source_users_dict.items():
                sheet.append([key, 
                              details[user_headers[1]], 
                              details[user_headers[2]], 
                              details[user_headers[3]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.

    def build_project_data(self) -> None:
        project_headers = ["key",
                           "source_name", 
                           "target_key", 
                           "target_name"]
        source_projects = self.project.jira.projects(included_archived=False)
        source_project_dict = {}
        for project in source_projects:
            source_project_dict[project[project_headers[0]]] = {
                project_headers[1]: project["name"], 
                project_headers[2]: project["key"],
                project_headers[3]: project["name"]
            } 
        if self.build_mapping_json:
            self.logger.info("Writing project to JSON Project Map File")
            dict_to_file(dict(sorted(source_project_dict.items())), f"{self.root_mapping_directory}/project_map.json")
        if self.build_excel_file:
            self.logger.info("Writing users to Excel Worksheet")
            sheet = self.workbook.create_sheet("Projects")
            sheet.append(project_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in source_project_dict.items():
                sheet.append([key, 
                              details[project_headers[1]], 
                              details[project_headers[2]], 
                              details[project_headers[3]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.

    def build_resolution_data(self) -> None:
        customfield_headers = ["name", 
                                "source_id", 
                                "source_description", 
                                "target_name",
                                "target_id", 
                                "target_description"]
        source_resolutions = self.project.jira.get_all_resolutions()
        self.resolutions_map = {}
        for resolution in source_resolutions:
            self.resolutions_map[resolution[customfield_headers[0]]] = {
                customfield_headers[1]: resolution["id"],
                customfield_headers[2]: resolution["description"],
                customfield_headers[3]: "",
                customfield_headers[4]: "",
                customfield_headers[5]: ""
            }
        if self.build_mapping_json:
            self.logger.info("Writing resolutions to JSON Resolution Map File")
            dict_to_file(dict(sorted(self.resolutions_map.items())), f"{self.root_mapping_directory}/resolutions_map.json")
        if self.build_excel_file:
            self.logger.info("Writing resolutions to Excel Worksheet")
            sheet = self.workbook.create_sheet("Resolutions")
            sheet.append(customfield_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in self.resolutions_map.items():
                sheet.append([key, 
                              details[customfield_headers[1]], 
                              details[customfield_headers[2]],
                              details[customfield_headers[3]], 
                              details[customfield_headers[4]],
                              details[customfield_headers[5]]
                              ])
            adjust_column_width(sheet)

    def build_customfield_data(self) -> None:
        customfield_headers = ["name", 
                                "source_id", 
                                "source_description", 
                                "source_type", 
                                "source_issue_count", 
                                "target_id", 
                                "target_name"]
        source_customfields = self.project.jira.get_custom_fields(start=0, limit=1000)
        ## Decided to build a dictionary object regarless if the dictionary will be written to mapping file.
        ## If needed can look to optimize for cpu/memory, but to get the project moving, just stick with one 
        ## datastructure for now.
        self.customfields_map = {}
        for customfield in source_customfields["values"]:
            self.customfields_map[customfield[customfield_headers[0]]] = {
                customfield_headers[1]: customfield["id"],
                customfield_headers[2]: customfield["description"],
                customfield_headers[3]: customfield["type"],
                customfield_headers[4]: customfield["issuesWithValue"],
                customfield_headers[5]: "",
                customfield_headers[6]: ""
            }
        if self.build_mapping_json:
            self.logger.info("Writing customfield to JSON CustomField Map File")
            dict_to_file(dict(sorted(self.customfields_map.items())), f"{self.root_mapping_directory}/customfields_map.json")
        if self.build_excel_file:
            self.logger.info("Writing customfield to Excel Worksheet")
            sheet = self.workbook.create_sheet("Custom Fields")
            sheet.append(customfield_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in self.customfields_map.items():
                sheet.append([key, 
                              details[customfield_headers[1]], 
                              details[customfield_headers[2]],
                              details[customfield_headers[3]], 
                              details[customfield_headers[4]],
                              details[customfield_headers[5]],
                              details[customfield_headers[6]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.

    def build_issuetypes_data(self) -> None:
        file_headers = ["name",
                        "source_id", 
                        "source_description", 
                        "source_subtask",
                        "target_id",
                        "target_name"]
        source_issuetypes = self.project.jira.get_issue_types()
        self.issuetypes_map = {}
        for issuetype in source_issuetypes:
            self.issuetypes_map[issuetype[file_headers[0]]] = {
                file_headers[1]: issuetype["id"],
                file_headers[2]: issuetype["description"],
                file_headers[3]: issuetype["subtask"],
                file_headers[4]: "",
                file_headers[5]: ""
            }
        if self.build_mapping_json:
            self.logger.info("Writing issuetypes to JSON Issue Type Map File")
            dict_to_file(dict(sorted(self.issuetypes_map.items())), f"{self.root_mapping_directory}/issuetypes_map.json")
        if self.build_excel_file:
            self.logger.info("Writing issuetypes to Excel Worksheet")
            sheet = self.workbook.create_sheet("Issue Types")
            sheet.append(file_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in self.issuetypes_map.items():
                sheet.append([key, 
                              details[file_headers[1]], 
                              details[file_headers[2]],
                              details[file_headers[3]], 
                              details[file_headers[4]],
                              details[file_headers[5]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.
    
    def build_status_data(self) -> None:
        file_headers = ["name",
                        "source_id", 
                        "source_description", 
                        "target_id",
                        "target_name"]
        source_statuses = self.project.jira.get_all_statuses()
        self.statuses_map = {}
        for status in source_statuses:
            self.statuses_map[status[file_headers[0]]] = {
                file_headers[1]: status["id"],
                file_headers[2]: status["description"],
                file_headers[3]: "",
                file_headers[4]: ""
            }
        if self.build_mapping_json:
            self.logger.info("Writing statuses to JSON Status Type Map File")
            dict_to_file(dict(sorted(self.statuses_map.items())), f"{self.root_mapping_directory}/status_map.json")
        if self.build_excel_file:
            self.logger.info("Writing statuses to Excel Worksheet")
            sheet = self.workbook.create_sheet("Statuses")
            sheet.append(file_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in self.statuses_map.items():
                sheet.append([key, 
                              details[file_headers[1]], 
                              details[file_headers[2]],
                              details[file_headers[3]], 
                              details[file_headers[4]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.


    def build_priorities_data(self) -> None:
        file_headers = ["name",
                        "source_id", 
                        "source_description", 
                        "target_id",
                        "target_name"]
        source_priorites = self.project.jira.get_all_priorities()
        self.priorities_map = {}
        for priority in source_priorites:
            self.priorities_map[priority[file_headers[0]]] = {
                file_headers[1]: priority["id"], 
                file_headers[2]: priority["description"], 
                file_headers[3]: "",
                file_headers[4]: ""
            } 
        if self.build_mapping_json:
            self.logger.info("Writing priorities to JSON Priority Map File")
            dict_to_file(dict(sorted(self.priorities_map.items())), f"{self.root_mapping_directory}/priority_map.json")
        if self.build_excel_file:
            self.logger.info("Writing priorities to Excel Worksheet")
            sheet = self.workbook.create_sheet("Priorities")
            sheet.append(file_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in self.priorities_map.items():
                sheet.append([key, 
                              details[file_headers[1]], 
                              details[file_headers[2]],
                              details[file_headers[3]], 
                              details[file_headers[4]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.

    def build_roles_data(self) -> None:
        file_headers = ["name",
                        "source_id", 
                        "source_description", 
                        "target_id",
                        "target_name",
                        "target_description"]
          
        source_roles = self.project.jira.get_all_global_project_roles()
        source_roles_dict = {}
        for role in source_roles:
            source_roles_dict[role["name"]] = {
                file_headers[1]: role["id"], 
                file_headers[2]: role["description"], 
                file_headers[3]: "",
                file_headers[4]: "",
                file_headers[5]: ""
            } 
        if self.build_mapping_json:
            self.logger.info("Writing roles to JSON Roles Map File")
            dict_to_file(dict(sorted(source_roles_dict.items())), f"{self.root_mapping_directory}/roles_map.json")
        if self.build_excel_file:
            self.logger.info("Writing roles to Excel Worksheet")
            sheet = self.workbook.create_sheet("Roles")
            sheet.append(file_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in source_roles_dict.items():
                sheet.append([key, 
                              details[file_headers[1]], 
                              details[file_headers[2]],
                              details[file_headers[3]], 
                              details[file_headers[4]],
                              details[file_headers[5]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.

    def build_workflow_data(self) -> None:
        file_headers = ["id",
                        "source_name", 
                        "source_description", 
                        "target_id",
                        "target_name",
                        "target_description"]
        source_workflows = self.project.jira.get_all_workflows()
       
        source_workflows_dict = {}
        for workflow in source_workflows:
            source_workflows_dict[workflow["id"]] = {
                "source_name": workflow["name"], 
                "source_description": workflow["description"], 
                "target_id": "",
                "target_name": "",
                "target_description": ""
            } 
        if self.build_mapping_json:
            self.logger.info("Writing workflows to JSON Workflow Map File")
            dict_to_file(dict(sorted(source_workflows_dict.items())), f"{self.root_mapping_directory}/workflow_map.json")
        if self.build_excel_file:
            self.logger.info("Writing workflows to Excel Worksheet")
            sheet = self.workbook.create_sheet("Workflows")
            sheet.append(file_headers)
            # TODO: try simple loop for now.  Will look for ways to optimize memory/cpu if excel file is used in final product.
            for key, details in source_workflows_dict.items():
                sheet.append([key, 
                              details[file_headers[1]], 
                              details[file_headers[2]],
                              details[file_headers[3]], 
                              details[file_headers[4]],
                              details[file_headers[5]],
                              details[file_headers[6]]
                              ])
            adjust_column_width(sheet)
        ## TODO: eventually return a boolean pass/fail.

    def build_workflow_schemes_data(self) -> None:
        source_workflow_schemes = self.project.get_workflow_schemes()
        if self.build_mapping_json:
            source_workflow_schems_dict = {}
            #dict_to_file(source_workflow_schemes, "./tmp/workflowscheme.json")
            for workflow_scheme in source_workflow_schemes:
                pass
                #print(workflow_scheme)
                #source_workflows_dict[str(workflow_scheme["id"])] = {
                    #"source_name": workflow_scheme["name"], 
                    #"source_description": workflow_scheme["description"], 
                #    "target_id": "",
                #    "target_name": "",
                #    "target_description": ""
                #} 
            self.logger.info("Writing workflowscheme to JSON Workflow Scheme Map File")
            dict_to_file(dict(sorted(source_workflow_schems_dict.items())), f"{self.root_mapping_directory}/workflowscheme_map.json")

        ## TODO: eventually return a boolean pass/fail.

    ## TODO: Right now this only will work if it is run right after creating the map files.  Need to add extra logic in here to read from
    ## the existing files if the dictionary is empty.
    def compare_source_map_files(self, target_jira: FDJira) -> None:
        ## Idea to try to map the configuration files based on name.  If the name is not the same, then it will have to be manually mapped.
        
        ## Compare Custom Fields
        target_customfields = target_jira.get_custom_fields(limit=500)
        for customfield in target_customfields["values"]:
            if customfield["name"] in self.customfields_map:
                self.customfields_map[customfield["name"]]["target_id"] = customfield["id"]
                self.customfields_map[customfield["name"]]["target_name"] = customfield["name"]
        
        self.logger.info("Re-Writing customfield to JSON CustomField Map File")
        dict_to_file(dict(sorted(self.customfields_map.items())), f"{self.root_mapping_directory}/customfields_map.json")

        ## Compare Resolution
        target_resolutions = target_jira.get_all_resolutions()
        for resolution in target_resolutions:
            if resolution["name"] in self.resolutions_map:
                self.resolutions_map[resolution["name"]]["target_name"] = resolution["name"]
                self.resolutions_map[resolution["name"]]["target_id"] = resolution["id"]
                self.resolutions_map[resolution["name"]]["target_description"] = resolution["description"]
        
        self.logger.info("Re-Writing resolution to JSON Resolution Map File")
        dict_to_file(dict(sorted(self.resolutions_map.items())), f"{self.root_mapping_directory}/resolutions_map.json")

        ## Compare Issue Types
        target_issuetypes = target_jira.get_issue_types()
        for issuetype in target_issuetypes:
            if issuetype["name"] in self.issuetypes_map:
                self.issuetypes_map[issuetype["name"]]["target_id"] = issuetype["id"]
                self.issuetypes_map[issuetype["name"]]["target_name"] = issuetype["name"]

        self.logger.info("Re-Writing Issue Types to JSON Issue Type Map File")
        dict_to_file(dict(sorted(self.issuetypes_map.items())), f"{self.root_mapping_directory}/issuetypes_map.json")

        ## Compare Prorities
        target_priorites = target_jira.get_all_priorities()
        for priority in target_priorites:
            if priority["name"] in self.priorities_map:
                self.priorities_map[priority["name"]]["target_id"] = priority["id"]
                self.priorities_map[priority["name"]]["target_name"] = priority["name"]

        self.logger.info("Re-Writing Priorities to JSON Priority Map File")
        dict_to_file(dict(sorted(self.priorities_map.items())), f"{self.root_mapping_directory}/priority_map.json")

        ## Compare Statuses
        target_statuses = target_jira.get_all_statuses()
        for status in target_statuses:
            if status["name"] in self.statuses_map:
                self.statuses_map[status["name"]]["target_id"] = status["id"]
                self.statuses_map[status["name"]]["target_name"] = status["name"]

        self.logger.info("Re-Writing Statuses to JSON Priority Map File")
        dict_to_file(dict(sorted(self.statuses_map.items())), f"{self.root_mapping_directory}/status_map.json")
    
    def build_source_map_files(self) -> None:
        try:      
            self.logger.info(f"Begin source Jira data mapping for project {self.project.project_key}...")

            self.build_user_data()
            self.build_project_data()
            self.build_customfield_data()
            self.build_issuetypes_data()
            self.build_priorities_data()
            self.build_resolution_data()
            self.build_roles_data()
            self.build_status_data()
                        
            # TODO: Need to work on this, errors when run.
            #self.build_workflow_data()
            #self.build_workflow_schemes_data()    
            # TODO: Implement the remaining map files listed below.
            ## Implement Project Types Mapping  jira.get_all_project_types()
            ## Implement Notificaiton Scheme Mapping
            ## Implement Permission Scheme Mapping
            ## Implement Issue Security Scheme Mapping   
            ## Implement Filter Mapping. -> Does not appear to have a filter 'search' or get all filter endpoint.. bummer.

            ## If Excel option was passed, then write the workbook created to a file.
            if self.build_excel_file:
                ## Delete initial sheet
                tmpsheet = self.workbook["Sheet"]
                if tmpsheet:
                    self.workbook.remove(tmpsheet)
                filename = f"./maps/excel/{self.build_excel_filename}"
                create_file_directory(filename)
                self.logger.info("Writing Excel Workbook")
                # TODO: Error handling. Make sure file is not open or write protected.
                self.workbook.save(filename)   
            
            self.logger.info("Jira Data mapped successfully.")

        except Exception as e:
            print(e)
