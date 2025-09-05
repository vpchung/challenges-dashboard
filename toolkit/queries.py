import re

def query_challenges():
    """Return a list of challenges.
    
    Currently using 'Challenge' in the project name to signify as a challenge
    (not most accurate though). Waiting on support to query Challenge objects.
    """

    return """
    WITH syn_users AS (
        SELECT
            id,
            user_name
        FROM
            synapse_data_warehouse.synapse.userprofile_latest
    )
    SELECT
        DATE(created_on) as date,
        user_name AS project_creator,
        name,
        project_id
    FROM
        synapse_data_warehouse.synapse.node_latest
    LEFT JOIN
        syn_users
    ON syn_users.id = created_by
    WHERE
        node_type = 'project'
        AND name LIKE ANY('%Challenge', 'BraTS ____' ,'FeTS% ____')
        AND is_public
    ORDER BY date DESC
    """


def query_challenge_info(syn_id):
    syn_id = re.search(r"^(syn)?(\d{1,8})$", syn_id).group(2)
    return f"""
    SELECT
        name
    FROM
        synapse_data_warehouse.synapse.node_latest
    WHERE
        project_id = {syn_id} AND
        node_type = 'project'
    LIMIT 1
    """


def query_data_download_counts(syn_id):
    """Return the number of data downloads for a given challenge."""

    syn_id = re.search(r"^(syn)?(\d{1,8})$", syn_id).group(2)
    return f"""
    WITH challenge_files AS (
        SELECT
            id AS node_id,
            name as filename,
            file_handle_id
        FROM
            synapse_data_warehouse.synapse.node_latest
        WHERE
            project_id = {syn_id} AND
            node_type = 'file' AND
            name NOT LIKE '%_logs.zip' AND
            name NOT LIKE '%_log.txt' AND
            name NOT LIKE '%_docker.log' AND
            name NOT LIKE '%predictions.%' AND
            name NOT LIKE 'mlcube.yaml' AND
            name NOT LIKE 'parameters.yaml' AND
            name NOT LIKE 'additional_files.tar.gz' AND
            name NOT LIKE '%scores.csv'
    ), downloads AS (
        SELECT
            challenge_files.*,
            objectdownload_event.user_id,
            objectdownload_event.record_date,
            objectdownload_event.file_handle_id
        FROM
            challenge_files
        LEFT JOIN
            synapse_data_warehouse.synapse_event.objectdownload_event ON
            challenge_files.file_handle_id = objectdownload_event.file_handle_id
        WHERE
            objectdownload_event.project_id = {syn_id}
    )
    SELECT
        node_id,
        MAX(filename) AS filename,
        COUNT(record_date) AS number_of_downloads
    FROM
        downloads
    GROUP BY
        node_id
    ORDER BY
        number_of_downloads DESC;
    """
