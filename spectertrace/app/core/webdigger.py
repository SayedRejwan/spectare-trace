from waybackpy import WaybackMachineCDXServerAPI

def get_archived_urls(domain):
    urls = WaybackMachineCDXServerAPI(domain, user_agent="SpecterTrace")
    return [x.archive_url for x in urls.snapshots()]