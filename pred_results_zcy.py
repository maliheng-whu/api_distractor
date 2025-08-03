import pickle
import torch
from tqdm import tqdm
import pandas as pd

# dotCMS_core, hazelcast_hazelcast, eclipse_che, prestodb_presto, wildfly_wildfly
repo_name = 'dotCMS_core'
baseurl = 'F:/实验/pcg/datas/'
with open(f'{baseurl}{repo_name}/alldata/issue_embed.pkl', 'rb') as f:
    bug_e = pickle.load(f)
with open(f'{baseurl}{repo_name}/alldata/developer_embed.pkl', 'rb') as f:
    developer_e = pickle.load(f)
with open(f'{baseurl}{repo_name}/alldata/dataset_field2token_id.pkl', 'rb') as f:
    field2token_id = pickle.load(f)
all_scores = torch.matmul(bug_e, developer_e.transpose(0, 1))
with open(f'F:/github数据集/crawl_data/{repo_name}/issue/issue_fixer1', 'rb') as f:
    issue_fixer = pickle.load(f)
with open(f'F:/github数据集/crawl_data/{repo_name}/mapping_developers/developer_nodes_dict.pkl', 'rb') as f:
    developer_nodes_dict = pickle.load(f)
inverted_developer_nodes_dict = {value: key for key, value in developer_nodes_dict.items()}
with open(f'F:/github数据集/crawl_data/{repo_name}/issue/issue_nodes_dict.pkl', 'rb') as f:
    issue_nodes_dict = pickle.load(f)
with open(f'F:/github数据集/crawl_data/{repo_name}/issue/issues_with_labels.pkl', 'rb') as f:
    issue_df = pickle.load(f)
inverted_field2item_id = {value: key for key, value in field2token_id['item_id'].items()}



# 只要all_scores后10%的数据当测试集
test_num = int((bug_e.shape[0] - 1) / 10)
test_nodes = list(range(bug_e.shape[0] - test_num - 1, bug_e.shape[0] - 1))
test_scores = all_scores[-test_num:]
# 生成labels
labels1 = []
for issue_id, pos_devs in issue_fixer.items():
    issue_node = issue_nodes_dict[issue_id]
    if issue_node in test_nodes:
        pos_idxs = [field2token_id['item_id'][str(developer_nodes_dict[dev_id])] for dev_id in pos_devs]
        labels1.append(torch.tensor(pos_idxs, dtype=torch.long))

# 获取每个issue的最高得分索引
_, predicted_indices = torch.max(test_scores, dim=1)
# 初始化准确率计数器
correct_predictions1 = 0
for predicted_idx, positive_indices in zip(predicted_indices, labels1):
    # 检查预测的索引是否在正样本索引列表中
    if predicted_idx.item() in positive_indices:
        correct_predictions1 += 1
accuracy1 = correct_predictions1 / test_num


# 初始化 MRR 的总和
reciprocal_rank = []
at_k = [0] * 10  # 计算前top10的结果
# 遍历每个样本计算MRR
for i in range(test_num):
    candidate_score = {dev_id: score for dev_id, score in enumerate(test_scores[i])}
    sorted_candidate_score = dict(sorted(candidate_score.items(), key=lambda item: item[1], reverse=True))
    ranked_candidates = list(sorted_candidate_score.keys())
    ranked_candidates_index = {dev_id: rank_index for rank_index, dev_id in enumerate(ranked_candidates)}
    # 找到第一个相关开发者的索引位置（即第一个True的位置）
    relevant_indices = labels1[i].tolist()
    if len(relevant_indices) > 0:  # 确保存在相关开发者  numel()是统计数量的吧
        # 找到第一个相关开发者的排名（索引位置加1，因为排名通常从1开始）
        top_rank = min([ranked_candidates_index[dev_id] for dev_id in relevant_indices])
        reciprocal_rank.append(1 / (top_rank + 1))
        if (top_rank + 1) <= 10:
            at_k[top_rank] += 1

mrr = sum(reciprocal_rank) / test_num
hit_k = [sum(at_k[:k + 1]) / test_num for k in range(10)]

print('accuracy:', accuracy1, 'mrr:', mrr, 'hit_k:', hit_k)





