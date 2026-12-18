%% Thermo Front-End Device Emulator Substitute -- MATLAB Mobile demo
% Device substitute only, SIMULATED data. Detects substitute services (SIMULATED data),
% synchronizes 7.5 kHz macro / 30 kHz micro timelines, and exercises
% the closed-loop gate placeholder. No hardware, no network, no
% clinical claim. external_actions_enabled = false.
%
% MATLAB Mobile: upload this matlab/ folder to MATLAB Drive, open
% this file in the app, and tap Run. No toolboxes required.

clear; clc;
fprintf('=== Thermo MATLAB Mobile layer (SIMULATED) ===\n');

services = thermo_detect_services();
sync = thermo_sync_timestamps(1.0, 0);

% Synthetic macro-rate trace for visual check (not recorded data).
t = sync.t_macro_s;
ecg_like = exp(-((mod(t, 1) - 0.2) .^ 2) / (2 * 0.01 ^ 2)); % 60 bpm bumps
figure; plot(t, ecg_like);
xlabel('Time (s)'); ylabel('Synthetic amplitude (a.u.)');
title('SIMULATED macro-rate trace @ 7.5 kS/s');

% Gate: default call must deny (fail closed); matched token allows
% a substitute decision only (SIMULATED data) -- still no hardware command.
denied  = thermo_closed_loop_gate();
allowed = thermo_closed_loop_gate( ...
    struct('amp_ua', 100, 'pulse_width_us', 100, 'freq_hz', 100, 'duration_s', 1), ...
    [], 7, 7);
assert(~denied.allowed && allowed.allowed && ~allowed.hardware_command_sent);

fprintf('Services: %d | macro samples: %d | micro samples: %d\n', ...
    numel(services), numel(sync.t_macro_s), numel(sync.t_micro_s));
fprintf('Done. SIMULATED only -- no hardware command was sent; substitute only.\n');
