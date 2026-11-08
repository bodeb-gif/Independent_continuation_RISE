from pathlib import Path
import sys
PROJECT = Path('/home/ec2-user/SageMaker/election_arm')
ORIGINAL_PACK = PROJECT / 'validation_followup_20261107' / 'review_v2'
RECALL_OUTPUT = PROJECT / 'recall_resolution_20261107'
sys.path.insert(0, str(ORIGINAL_PACK))
from proquest_followup_tdm import Workspace
w = Workspace(PROJECT, ORIGINAL_PACK)
sys.path.insert(0, str(RECALL_OUTPUT))
from proquest_recall_source_review import RecallSourceReview
s = RecallSourceReview(w, PROJECT / 'data/scored/proquest/recall_215_20261025_v1', RECALL_OUTPUT / 'events')
print(s.verify_pipeline_lineage())
print('Ready for explicit source comparisons:', len(s.active), 'articles with second-inventory annotations')
