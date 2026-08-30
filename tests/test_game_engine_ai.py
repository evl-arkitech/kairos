"""
Unit & Integration Tests for EVOLV3D Game Engine AI & Unity Sentis NPU Pipeline.
Verifies Sensory Perception, GOAP Planning, Behavior Trees, Sentis NPU Inference, Two-Bone IK, and C++ headers.
"""

import math
import pytest
import asyncio

from ryzen_ai.games.engine_ai import (
    BlackboardState,
    SensoryPerceptionSystem,
    GOAPAction,
    GOAPGoal,
    GOAPPlanner,
    BTSelector,
    BTSequence,
    BTCondition,
    BTActionNode,
    BTStatus,
    SentisNPUGameInferenceEngine,
    InverseKinematicsController,
    GameEngineAISuite
)
from ryzen_ai.games.studio_engine import GameStudioEngine
from ryzen_ai.agents.game_agent import GameStudioAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage


def test_sensory_perception_vision_cone():
    perception = SensoryPerceptionSystem(fov_degrees=90.0, max_view_distance=20.0)
    npc_pos = [0.0, 0.0, 0.0]
    npc_forward = [0.0, 0.0, 1.0]

    # Target directly in front
    target_in_front = [0.0, 0.0, 10.0]
    can_see, conf = perception.check_vision(npc_pos, npc_forward, target_in_front)
    assert can_see is True
    assert conf > 0.4

    # Target behind NPC (outside FOV)
    target_behind = [0.0, 0.0, -5.0]
    can_see_behind, conf_behind = perception.check_vision(npc_pos, npc_forward, target_behind)
    assert can_see_behind is False
    assert conf_behind == 0.0

    # Occluded target
    can_see_occ, conf_occ = perception.check_vision(npc_pos, npc_forward, target_in_front, is_occluded=True)
    assert can_see_occ is False


def test_sensory_perception_acoustic_hearing():
    perception = SensoryPerceptionSystem(hearing_range=20.0)
    npc_pos = [0.0, 0.0, 0.0]

    # Close sound
    close_noise = [2.0, 0.0, 2.0]
    can_hear, vol = perception.check_hearing(npc_pos, close_noise, noise_intensity=1.0)
    assert can_hear is True
    assert vol > 0.4

    # Far sound beyond hearing range
    far_noise = [30.0, 0.0, 30.0]
    can_hear_far, vol_far = perception.check_hearing(npc_pos, far_noise, noise_intensity=1.0)
    assert can_hear_far is False
    assert vol_far == 0.0


def test_goap_planner_action_sequence():
    actions = [
        GOAPAction(name="ScoutArea", cost=1.0, preconditions={"idle": True}, effects={"area_scouted": True}),
        GOAPAction(name="AcquireKeycard", cost=2.0, preconditions={"area_scouted": True}, effects={"has_keycard": True}),
        GOAPAction(name="UnlockVault", cost=1.5, preconditions={"has_keycard": True}, effects={"vault_unlocked": True}),
    ]
    planner = GOAPPlanner(actions)

    initial_state = {"idle": True, "area_scouted": False, "has_keycard": False, "vault_unlocked": False}
    goal = GOAPGoal(name="AccessVault", target_conditions={"vault_unlocked": True})

    plan = planner.plan(initial_state, goal)
    assert plan is not None
    assert len(plan) == 3
    assert [a.name for a in plan] == ["ScoutArea", "AcquireKeycard", "UnlockVault"]


def test_behavior_tree_reactive_execution():
    blackboard = BlackboardState()
    blackboard.player_visible = True
    blackboard.suspicion_level = 0.8

    executed_actions = []

    def freeze_action(bb: BlackboardState) -> str:
        executed_actions.append("FREEZE")
        return BTStatus.SUCCESS

    def patrol_action(bb: BlackboardState) -> str:
        executed_actions.append("PATROL")
        return BTStatus.SUCCESS

    # Sequence: If player visible -> Freeze
    freeze_seq = BTSequence([
        BTCondition(lambda bb: bb.player_visible, name="PlayerSeen"),
        BTActionNode(freeze_action, name="FreezePose")
    ])

    # Selector: Freeze if seen, else Patrol
    root = BTSelector([freeze_seq, BTActionNode(patrol_action, name="Patrol")])

    status = root.tick(blackboard)
    assert status == BTStatus.SUCCESS
    assert executed_actions == ["FREEZE"]

    # When player is not visible
    blackboard.player_visible = False
    executed_actions.clear()
    status2 = root.tick(blackboard)
    assert status2 == BTStatus.SUCCESS
    assert executed_actions == ["PATROL"]


def test_sentis_npu_inference_distribution():
    npu_engine = SentisNPUGameInferenceEngine()
    sensory_vector = [0.1, 1.0, 1.0, 0.9, 0.0, 0.8] + [0.0] * 10

    res = npu_engine.infer_npc_action_distribution(sensory_vector)
    assert res["model"] == "Sentis-Mannequin-Tactical-AI"
    assert res["predicted_action"] in ["PATROL", "INVESTIGATE", "STALK_SILENT", "CHARGE_ATTACK"]
    assert res["confidence"] > 0.0
    assert res["latency_ms"] < 20.0
    assert sum(res["action_probabilities"].values()) == pytest.approx(1.0, abs=0.01)


def test_two_bone_inverse_kinematics():
    root = [0.0, 0.0, 0.0]
    target = [1.0, 1.0, 0.0]

    ik_res = InverseKinematicsController.solve_two_bone_ik(root, target, bone1_len=1.0, bone2_len=1.0)
    assert ik_res["is_reachable"] is True
    assert ik_res["target_distance"] > 0.0
    assert ik_res["root_angle_rad"] > 0.0
    assert ik_res["joint_angle_rad"] > 0.0


def test_game_engine_ai_suite_tick():
    suite = GameEngineAISuite()
    tick_result = suite.execute_ai_tick(
        npc_pos=[0.0, 0.0, 10.0],
        npc_forward=[0.0, 0.0, -1.0],
        player_pos=[0.0, 0.0, 2.0],
        player_noise=0.5,
        player_looking_at_npc=False
    )

    assert "sensory" in tick_result
    assert "sentis_npu_inference" in tick_result
    assert "goap_planning" in tick_result
    assert "inverse_kinematics" in tick_result
    assert tick_result["sensory"]["player_visible"] is True


@pytest.mark.asyncio
async def test_game_studio_agent_engine_ai_action():
    bus = A2ABus()
    agent = GameStudioAgent("game_agent", bus)

    # Test synthesize_sentis_ai action
    msg = A2AMessage(
        sender_id="test",
        recipient_id="game_agent",
        action="generate_engine_ai",
        payload={"target_game": "The Warehouse Experiments"}
    )
    resp = await agent.handle_message(msg)
    assert resp.status == "SUCCESS"
    assert resp.result["status"] == "ENGINE_AI_SYNTHESIZED"
    assert resp.result["engine_ai"]["architecture"] == "UNITY_SENTIS_NPU_GOAP_HYBRID"

    # Test execute_sentis_npu_inference action
    inf_msg = A2AMessage(
        sender_id="test",
        recipient_id="game_agent",
        action="execute_sentis_npu_inference",
        payload={"sensory_vector": [0.3, 1.0, 0.0, 0.6]}
    )
    inf_resp = await agent.handle_message(inf_msg)
    assert inf_resp.status == "SUCCESS"
    assert inf_resp.result["status"] == "SENTIS_NPU_INFERENCE_COMPLETED"

