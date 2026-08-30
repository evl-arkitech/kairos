"""
Unit Tests for Ecosystem Cron Scheduler and Desktop Game Project Routines.
"""

import asyncio
from ryzen_ai.cron.ecosystem_cron import EcosystemCronScheduler, ECOSYSTEM_CRON_EXPRESSION


def test_cron_scheduler_initialization():
    scheduler = EcosystemCronScheduler()
    assert scheduler.cron_expression == ECOSYSTEM_CRON_EXPRESSION
    assert scheduler.cron_expression == "0 3,6,9,12,15,18,21 * * *"
    assert len(scheduler.projects) == 3
    assert "The Warehouse Experiment" in scheduler.projects
    assert "Mimik Zero Trust" in scheduler.projects
    assert "Self Evaluation + Upgrade" in scheduler.projects


def test_cron_wakeup_execution():
    scheduler = EcosystemCronScheduler()
    result = asyncio.run(scheduler.execute_scheduled_wakeup(trigger_source="UNIT_TEST"))

    assert "cron_expression" in result
    assert result["cron_expression"] == "0 3,6,9,12,15,18,21 * * *"
    assert "projects_executed" in result
    
    projects = result["projects_executed"]
    assert projects["warehouse_experiment_desktop"]["status"] == "SUCCESS_NATIVE_CPP_COMPILED"
    assert projects["mimik_zero_trust"]["status"] == "SUCCESS"
    assert projects["self_evaluation_upgrade"]["status"] == "SUCCESS"
