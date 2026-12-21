"""
Get's a list of elections and saves it into a file in the `data` folder
Designed to indicate when new elections have been created on MSL
"""

from utils import *


base_url = "https://www.guildofstudents.com/svc/voting/stats/election/paramstats/" + \
    "?groupIds=1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20&sortBy=itemname&sortDirection=ascending"


def get_election_list() -> None:
    # elections saved by previous runs, including any since removed from the website
    saved_elections = load_saved_elections("data/elections")
    highest_saved_id: int = max(saved_elections, default=0)

    print("[INFO] Fetching election list...")

    """
    We currently have no way to distinguish between no access to an election and it not existing
    As a workaround to this, we'll check every ID up to the highest one saved, then keep going until
    100 have failed in a row, at which point we assume that's all of them
    """
    max_failed_attempts: int = 100

    # the number of failed attempts to get an election, past the highest saved ID
    failed_attempts: int = 0

    # current ID to check
    current_id: int = 1

    while failed_attempts < max_failed_attempts:
        url = "https://www.guildofstudents.com/svc/voting/stats/election/paramstats/" + \
            str(current_id) + "?groupIds=1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20&sortBy=itemname&sortDirection=ascending"

        # get the election data
        data: Optional[dict] = get_data(url)

        # check if the title is "Unknown"
        if not data or data["Title"] == "Unknown":
            # increment failed attempts, ignoring gaps left by removed elections
            if current_id > highest_saved_id:
                failed_attempts += 1

            print("[INFO] Failed to get election with ID " + str(current_id) +
                  " (" + str(failed_attempts) + "/" + str(max_failed_attempts) + ")")

            current_id += 1
            continue

        if failed_attempts > 0:
            # reset failed attempts
            failed_attempts = 0

            print("[INFO] Reset failed attempts to 0.")

        print("[INFO] Got election with ID " + str(current_id))

        if current_id in saved_elections and is_worse(saved_elections[current_id], data):
            print("[INFO] Kept the saved copy of election " + str(current_id) + ", the new one has lost data")
        else:
            save_election_data_as_json(data, f"data/elections/{current_id}.json")
            saved_elections[current_id] = data

        # increment the ID
        current_id += 1

    # list every saved election, so ones removed from the website stay in the list
    election_list = {election_id: election["Title"] for election_id, election in sorted(saved_elections.items())}

    # save the election list to a json file
    save_formatted_data(election_list, "data/all_elections_active_list.json")

    # save the election list to a csv file
    save_dictionary_to_csv(election_list, "data/all_elections_active_list.csv")

    print("[INFO] Fetching election list... done!")


if __name__ == "__main__":
    get_election_list()
