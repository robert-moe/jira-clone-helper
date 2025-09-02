
from requests import HTTPError
from FDJira import FDJira
from utils import file_to_dict


# TODO: Implement the function
def verify_map_files(target_jira: FDJira):

    # loop through each map file, pull the id for the object in the destination jira.
    # call the API to verify that the id exists.  Keep a log of invalid IDs.

    # verify project mapping

    ### Project Map ###
    project_map = file_to_dict("./data/project_map.json")
    for project in project_map:
        try:
            value = target_jira.get_project(project, expand=None)
            print (f'** Found Project {project} in destination Jira.')
        except HTTPError as error:
            print (error)

    ### Custom Fields Map ###

    ### Issue Type Map ###

    ### Priority Map ####

    ### Roles Map ###

    ### User Map ###

    ### Workflow Scheme Map ###

