"""Настройка одноразового стенда OSS из стандартных шаблонов Maven."""
import json
import sys
from copy import deepcopy

data = json.load(sys.stdin)


def repos(group):
    items = data[group + "RepoConfigs"]
    return items.values() if isinstance(items, dict) else items


def add(group, item):
    items = data[group + "RepoConfigs"]
    if isinstance(items, dict):
        items[item["key"]] = item
    else:
        items.append(item)


def template(group, key):
    return deepcopy(next(r for r in repos(group) if r["key"] == key))


for key in ["myapp-local", "myapp-dev-local", "myapp-prod-local"]:
    repo = template("local", "libs-release-local")
    repo["key"] = key
    repo["packageType"] = "generic"
    repo["packageTypeConfig"] = {}
    repo["baseConfig"] = json.loads(json.dumps(repo["baseConfig"]).replace("maven-2-default", "simple-default"))
    add("local", repo)

remote = template("remote", "maven-remote")
remote["key"] = "maven-central"
remote["repoTypeConfig"]["url"] = "https://repo1.maven.org/maven2"
add("remote", remote)
virtual = template("virtual", "libs-release")
virtual["key"] = "myapp-all"
virtual = json.loads(json.dumps(virtual).replace("maven-remote", "maven-central"))
add("virtual", virtual)
json.dump(data, sys.stdout)

