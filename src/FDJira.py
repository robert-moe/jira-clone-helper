from typing import Any, Optional
from atlassian import Jira

"""
Class to implement a missing function in the Jira/Atlassian library.
"""
class FDJira(Jira):
    def __init__(self, url: str, *args: Any, **kwargs: Any):
        super().__init__(url, *args, **kwargs)


    def get_project_workflow_scheme(self, project_id_or_key: str, expand: Optional[str] = None):
        """
        Gets a permission scheme assigned with a project
        Use 'expand' to get details

        :param project_id_or_key: str
        :param expand: str
        :return: data of project permission scheme
        """
        base_url = self.resource_url("project")
        url = f"{base_url}/{project_id_or_key}/workflowscheme"
        params: dict = {}
        if expand:
            params["expand"] = expand
        return self.get(url, params=params)

    """   
    TO BE DELETED... 
    def get_source_projects(self):
        ## TODO: Need error handling
        projects = self.jira.projects(included_archived=False)
        return projects
    
    def get_custom_fields(self):
        ## TODO: Need error handling
        customfields = self.jira.get_custom_fields(start=0, limit=1000)
        return customfields
    
    def get_resolutions(self):
        ## TODO: Need error handling
        resolutions = self.jira.get_all_resolutions()
        return resolutions
    
    def get_issuetypes(self):
        ## TODO: Need error handling
        issuetypes = self.jira.get_issue_types()
        return issuetypes
    
    def get_priorities(self):
        ## TODO: Need error handling
        priorities = self.jira.get_all_priorities()
        return priorities
    
    def get_roles(self):
        ## TODO: Need error handling
        roles = self.jira.get_all_global_project_roles()
        return roles
    
    def get_statuses(self):
        ## TODO: Need error handling
        statuses = self.jira.get_all_statuses()
        return statuses
    
    def get_workflows(self):
        ## TODO: Need error handling
        workflows = self.jira.get_all_workflows()
        return workflows
    
    def get_workflow_schemes(self) -> Dict[str, dict]:
        ## TODO: Need error handling
        ## There is no endpoint to get all workflow schemes in the Jira REST V2 API unfortuantly.
        ## Will instead loop through every project in Jira.. use the /api/2/project/{projectkey}/workflowschme endpoint
        ## TODO: Will need to eventually optimize this without pulling project data twice, but for now it will work.
        source_workflowschemes = {}
        projects = self.get_source_projects()
        for project in projects:
            key = project["key"]
            workflowscheme = self.jira.get_project_workflow_scheme(key)
            if workflowscheme["id"] not in source_workflowschemes:
                source_workflowschemes[workflowscheme["id"]] = workflowscheme
        return source_workflowschemes
    """