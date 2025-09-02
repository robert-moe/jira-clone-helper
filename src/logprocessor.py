import re

from docopt import docopt
from typing import Any, Dict, List

def process_subtask(logfile: str, outfile: str) -> None:
    regex_group_pattern = r"\[ERR\] UNABLE TO CREATE SUB-TASK: (?P<Subtask>[a-zA-Z\d]+-[\d]+) PARENT: (?P<Parent>[a-zA-Z\d]+-[\d]+)"   
    try:
        parent_dict = {}

        with open(logfile, 'r') as file:
            log_file_contents = file.read()

        matches = re.findall(regex_group_pattern, log_file_contents, re.MULTILINE)
        for match in matches:
            # match Tuple = (SUB-TASK, PARENT)
            if match[1] in parent_dict:
                parent_dict[match[1]].append(match[0])
            else:
                parent_dict[match[1]] = [match[0]]

        jql_queries = buid_jql(parent_dict)
        write_file(jql_queries, outfile)
    except FileNotFoundError:
        print(f"File not found: {logfile}")
    except Exception as e:
        print(f"An error occurred: {e}")

def buid_jql(parent_dict: Dict[str, Any]) -> List[str]:
    jql_queries = []
    for key, values in parent_dict.items():
        subtasks = ", ".join(values)
        jql_queries.append(f"PARENT: {key} -> KEY IN({subtasks})")
    return jql_queries

def write_file(jql_queries: List[str], outfile: str) -> None:
    usage_instructions = """ Usage Instructions:
    1) In the Destination Jira, go to Issues -> Current Search
    2) For each line below, copy the "KEY IN(.....)" values and paste in the search box in Jira.
    3) Use the 'Bulk Change' tool to move the issues to a sub-task
        * Click on Tools -> Bulk Change "all xx issues"
        * Select all Issues using the checkbox -> Click Next
        * Select 'Move Issues' Option -> Click Next
        * Change the Issue Type from 'Task' to 'Sub-Task' 
        * Select the Parent Issue from file "PARENT: ABC-1234
        * Check the 'Use the above project and issue type pair for all other combinations' -> Click Next
        * Uncheck 'Send mail for this update' -> Click Next
        * Click 'Confirm'
"""
    try:
        with open(outfile, 'w') as file:
            file.write(usage_instructions + '\n')
            for query in jql_queries:
                file.write(query + '\n')
        print(f"File written to {outfile}")    
    except Exception as e:
        print(f"An error occurred: {e}")