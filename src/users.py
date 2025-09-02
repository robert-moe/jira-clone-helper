from utils import read_csv_with_header

from base_class import BaseClass
from atlassian import Jira

class UsersClient(BaseClass):
    def __init__(self, source_jira: Jira, target_jira: Jira):
        super().__init__()
        self.source_jira = source_jira
        self.target_jira = target_jira

    def migrate(self):

        # Issue in Jira 10: API does not return more than 100 results.
        # https://jira.atlassian.com/browse/JRASERVER-78520
        # https://jira.atlassian.com/browse/JRASERVER-78660

        self.logger.info("Migrating User data into New Jira Instance")
        fd_jira_users = read_csv_with_header("./data/cwd_user.csv")
        #new_csv_data = []
        #for row in csv_data:
        #    new_entry = {'user_name': row["lower_user_name"],
        #                    'first_name': row['first_name'],
        #                    'last_name': row['last_name'],
        #                    'email': row['lower_email_address'],
        #                    'active': row['active']}
        #    new_csv_data.append(new_entry)
        #dict_to_csv(new_csv_data, "./data/new_user_list.csv")
        for user in fd_jira_users:
            self.migrate_user(user)

    def migrate_user(self, user):
        self.logger.info(f'Migrating user {user["lower_user_name"]} - {user["lower_email_address"]}')

        # Check if the user is already part of the target Jira instance.
        target_user_response = self.target_jira.user_find_by_user_string(username=user['lower_email_address'], include_inactive_users=True)
        #print(target_user_response)
        #result = len(target_user_response)
        #print(result)
        if len(target_user_response) > 0:
            self.logger.info(f"A user with email {user['lower_email_address']} already exists.")
        else:
            self.create_jira_user(user)
            pass

    def create_jira_user(self, user):
         ## TODO: RBM do user create logic here...
        pass


