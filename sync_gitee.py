#!/usr/bin/env python3
# 把仓库根目录的 m3u 清单同步到 Gitee 对应仓库
# 用法: python sync_gitee.py <gitee仓库名> <远端文件路径> <本地文件路径>
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

OWNER = "chenfeiyu118"
TOKEN = os.environ["GITEE_TOKEN"]


def main():
    repo, path, local = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(local, "rb").read()
    b64 = base64.b64encode(data).decode()
    api = f"https://gitee.com/api/v5/repos/{OWNER}/{repo}/contents/{path}"

    fields = {
        "access_token": TOKEN,
        "content": b64,
        "message": f"sync {path} from GitHub",
        "branch": "master",
    }

    # 先取远端现有文件 sha（已存在则走更新）
    method = "PUT"
    try:
        req = urllib.request.Request(api + "?access_token=" + TOKEN)
        cur = json.load(urllib.request.urlopen(req, timeout=20))
        fields["sha"] = cur["sha"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            method = "POST"  # 远端还没有该文件，新建
        else:
            raise

    body = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(api, data=body, method=method)
    json.load(urllib.request.urlopen(req, timeout=20))
    print(f"Gitee 同步完成: {repo}/{path} ({len(data)} 字节)")


if __name__ == "__main__":
    main()
