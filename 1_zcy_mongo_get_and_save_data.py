import os
import pymongo
import pandas as pd
from properties import mongourl
from datetime import datetime
import time

# Connect to database
client = pymongo.MongoClient(mongourl)
db = client["githubdb"]

# Find issues with assignees, labels, priorities and types 确保满足以下条件的才返回
mongo_filter = {'$and': [{'assignee': {'$exists': True, '$ne': None}}, {'state': 'closed'}, {'repo_name': 'bndtools_bnd'}]}
# 只查询指定字段，忽略其他字段
mongo_projection = {'assignee': 1, 'assignees': 1, 'title': 1, 'body': 1, 'state': 1, 'closed_at': 1,
                    'closed_by': 1, 'user': 1, 'labels': 1, 'repo_name': 1}
issues = client['githubdb']['issues'].find(filter=mongo_filter, projection=mongo_projection)
list_issues = list(issues)

# Keep only the desired values (ids) of the nested objects
for issue in list_issues:
    # 有多个assignee的情况，暂时不考虑，直接按assignee字段的开发者来
    # if len(issue["assignees"]) > 1:
    #     print(len(issue["assignees"]))
    issue["assignee_id"] = issue["assignee"]["id"]
    issue["assignee_name"] = issue["assignee"]["login"]
    dt = datetime.strptime(issue["closed_at"], '%Y-%m-%dT%H:%M:%SZ')
    issue["closed_at"] = int(time.mktime(dt.timetuple()))
    try:
        issue["closed_by_id"] = issue["closed_by"]["id"]
        issue["closed_by_name"] = issue["closed_by"]["login"]
    except Exception as e:
        issue["closed_by_id"] = ''
        issue["closed_by_name"] = ''
    try:
        labels = []
        for label in issue["labels"]:
            labels.append(label["name"])
        issue["labels"] = labels
    except Exception as e:
        issue["labels"] = []

# Convert data to dataframe and save to csv file
datafolder = 'F:\\github数据集\\data\\'
datapath = os.path.join(datafolder, "1_mongo.csv")
mongo_df = pd.DataFrame(list_issues, columns=['_id', 'repo_name', 'assignee_id', 'assignee_name', 'title', 'body',
                  'labels', 'closed_at', 'closed_by_id', 'closed_by_name', 'state'])
mongo_df.to_csv(datapath, sep='\t', encoding='utf-8')
