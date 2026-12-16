from mcp_cron_jobs.check_tools import check_tools
from datetime import datetime

job_list = {
    "check_tools": check_tools
}


def add_job(scheduler, mcp_handle, verbose=1):
    for job in job_list:
        scheduler.add_job(job_list[job],
                          trigger="interval",
                          id=job + "_" + datetime.now().strftime("%Y%m%d%H%M%S"),
                          minutes=0,
                          seconds=60,
                          max_instances=2,
                          args=[mcp_handle, verbose],
                          misfire_grace_time=30,
                          replace_existing=True,
                          )
