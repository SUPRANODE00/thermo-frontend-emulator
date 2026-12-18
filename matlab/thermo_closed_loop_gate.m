function decision = thermo_closed_loop_gate(request, limits, token, expected_token)
%THERMO_CLOSED_LOOP_GATE Closed-loop stimulation gate (PLACEHOLDER).
%   Device substitute only, SIMULATED data. This gate NEVER commands hardware:
%   external_actions_enabled is false and every decision is returned
%   for inspection/logging only. It mirrors the Python StimGate order:
%   node-lock fencing token first, then protocol limits, and only then
%   would hardware limits apply in thermo_frontend_emulator.py.
%
%   request: struct with amp_ua, pulse_width_us, freq_hz, duration_s
%   limits:  struct with max_amp_ua, max_pulse_width_us, max_freq_hz,
%            max_duration_s  (PLACEHOLDERS, not recommendations)
%   Default with no arguments: a request is built and DENIED, because
%   the placeholder token does not match -- fail closed by design.

    if nargin < 1 || isempty(request)
        request = struct('amp_ua', 100, 'pulse_width_us', 100, ...
                         'freq_hz', 100, 'duration_s', 1);
    end
    if nargin < 2 || isempty(limits)
        limits = struct('max_amp_ua', 2000, 'max_pulse_width_us', 500, ...
                        'max_freq_hz', 200, 'max_duration_s', 10);
    end
    if nargin < 3 || isempty(token),          token = 0;          end
    if nargin < 4 || isempty(expected_token), expected_token = -1; end

    decision = struct('allowed', false, 'reason', '', ...
        'data_state', 'SIMULATED', 'external_actions_enabled', false, ...
        'hardware_command_sent', false);

    if token ~= expected_token
        decision.reason = 'DENIED: stale/missing node-lock fencing token';
    elseif request.amp_ua > limits.max_amp_ua
        decision.reason = 'DENIED: amplitude over placeholder protocol limit';
    elseif request.pulse_width_us > limits.max_pulse_width_us
        decision.reason = 'DENIED: pulse width over placeholder protocol limit';
    elseif request.freq_hz > limits.max_freq_hz
        decision.reason = 'DENIED: frequency over placeholder protocol limit';
    elseif request.duration_s > limits.max_duration_s
        decision.reason = 'DENIED: duration over placeholder protocol limit';
    else
        % Even an in-limit, correctly fenced request only yields a
        % substitute decision (SIMULATED data). Delivery stays in the Python device substitute.
        decision.allowed = true;
        decision.reason = 'SIMULATED-ALLOW: no hardware command sent';
    end
    fprintf('[SIMULATED] Gate: %s\n', decision.reason);
end
