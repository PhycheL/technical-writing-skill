"""问题清单和输出：文本每个问题一行，--json 时输出一个 JSON 对象。"""
from __future__ import annotations

import json
import sys

LEVEL_NAME = {'error': '错误', 'warning': '预警', 'info': '提示'}
LEVEL_ORDER = {'error': 0, 'warning': 1, 'info': 2}


class Issue:
    def __init__(self, check, level, file, line, message, excerpt=''):
        self.check = check
        self.level = level
        self.file = file
        self.line = line          # 从 1 起；None 表示不落在某一行
        self.message = message
        self.excerpt = excerpt

    def as_dict(self):
        return {'check': self.check, 'level': self.level, 'file': self.file, 'line': self.line,
                'message': self.message, 'excerpt': self.excerpt}


class Report:
    def __init__(self, file=None):
        self.file = file
        self.issues = []

    def add(self, check, level, line, message, excerpt='', file=None):
        """line 从 0 起（None 表示不落在某一行）；记下时换成从 1 起。"""
        if level == 'off':
            return
        if excerpt and len(excerpt) > 80:
            excerpt = excerpt[:80] + '…'
        self.issues.append(Issue(check, level, file or self.file, None if line is None else line + 1,
                                 message, excerpt))

    def count(self, level):
        return sum(1 for i in self.issues if i.level == level)

    def summary(self):
        return {'error': self.count('error'), 'warning': self.count('warning'), 'info': self.count('info')}

    def sorted_issues(self):
        return sorted(self.issues, key=lambda i: (str(i.file), i.line if i.line is not None else 10 ** 9,
                                                  i.check, LEVEL_ORDER.get(i.level, 3)))

    def print_text(self, out=None):
        out = out or sys.stdout
        for issue in self.sorted_issues():
            line = '-' if issue.line is None else issue.line
            print(f'{issue.file}:{line}: [{issue.check} {LEVEL_NAME.get(issue.level, issue.level)}] {issue.message}',
                  file=out)
        s = self.summary()
        print(f'错误 {s["error"]}，预警 {s["warning"]}，提示 {s["info"]}', file=out)


def dump_json(payload):
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
