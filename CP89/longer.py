"""Repeat the primary stream with a higher maximum number of finite slices."""
import run as study
import json
from pathlib import Path

class Longer(study.Workspace):
    def enqueue(self,row,parent=None):
        if row['kind'] in ('panel','fit','separate'):
            row=dict(row,slices=6)
        return super().enqueue(row,parent)

if __name__=='__main__':
    study.HERE=study.HERE/'longer'
    study.HERE.mkdir(exist_ok=True)
    study.Workspace=Longer
    for a in ['shared-both','answers-both','reset-both']:
        study.run(a,'original')
