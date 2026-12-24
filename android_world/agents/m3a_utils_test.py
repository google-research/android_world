# Copyright 2026 The android_world Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Unit tests for m3a_utils HTML report generation."""

import importlib.util
import pathlib
import sys
import types

import numpy as np


def _load_m3a_utils():
  mod_path = pathlib.Path(__file__).resolve().parent / 'm3a_utils.py'
  stubs = {}
  for name in (
      'cv2',
      'PIL',
      'PIL.Image',
      'android_world',
      'android_world.env',
      'android_world.env.representation_utils',
  ):
    if name not in sys.modules:
      m = types.ModuleType(name)
      stubs[name] = m
      sys.modules[name] = m
  if 'android_world.env.representation_utils' in stubs:
    stubs['android_world.env.representation_utils'].UIElement = object
    stubs['android_world.env.representation_utils'].BoundingBox = object

  try:
    spec = importlib.util.spec_from_file_location('android_world.agents.m3a_utils', mod_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
  finally:
    for name in stubs:
      sys.modules.pop(name, None)


def _sample_task_result(template, is_successful, action_outputs):
  n = len(action_outputs)
  return {
      'task_template': template,
      'goal': f'Goal for {template}',
      'is_successful': is_successful,
      'run_time': 1.25,
      'episode_data': {
          'summary': ['step summary'] * n,
          'action_output': action_outputs,
          'before_screenshot': [None] * n,
          'after_screenshot': [None] * n,
      },
  }


def test_fail_only_filters_float_success_and_keeps_failure_and_nan():
  m3a_utils = _load_m3a_utils()
  results = [
      _sample_task_result('PassFloatTask', 1.0, ['Reason: ok\nAction: {"action_type": "status"}']),
      _sample_task_result('FailFloatTask', 0.0, ['Reason: fail\nAction: {"action_type": "status"}']),
      _sample_task_result('ErrorNanTask', float('nan'), [None]),
  ]

  html = m3a_utils.generate_eval_html_report(results, agent_type='T3A', fail_only=True)
  assert 'PassFloatTask' not in html
  assert 'FailFloatTask' in html
  assert 'ErrorNanTask' in html


def test_t3a_html_handles_none_action_output_without_crashing():
  m3a_utils = _load_m3a_utils()
  result = _sample_task_result('NoneOutputTask', 0.0, [None])
  html = m3a_utils.generate_single_task_html_for_gpt4_text(result)
  assert 'Output not in correct format.' in html
