function sync = thermo_sync_timestamps(duration_s, offset_us)
%THERMO_SYNC_TIMESTAMPS Align 7.5 kHz macro and 30 kHz micro timelines.
%   SIMULATED only: builds a common-clock sample map so macro-contact
%   samples (7.5 kS/s) and microwire / Analog+Digital I/O samples
%   (30 kS/s) share one timeline. Ratio is exactly 4:1, so every macro
%   sample coincides with every 4th micro sample. offset_us is a
%   placeholder alignment offset to replace with a measured value.
%   No hardware clock is read. external_actions_enabled = false.

    if nargin < 1 || isempty(duration_s), duration_s = 1.0; end
    if nargin < 2 || isempty(offset_us),  offset_us  = 0;   end
    assert(duration_s > 0, 'duration_s must be positive');

    fs_macro = 7500;    % Macro / Macro2+stim / PhysioD
    fs_micro = 30000;   % Micro2 / AnalogDigitalIO / Summit tick
    ratio = fs_micro / fs_macro;          % 4
    assert(ratio == floor(ratio), 'rates must divide evenly');

    n_macro = floor(duration_s * fs_macro);
    n_micro = floor(duration_s * fs_micro);

    sync = struct();
    sync.data_state = 'SIMULATED';
    sync.external_actions_enabled = false;
    sync.fs_macro_hz = fs_macro;
    sync.fs_micro_hz = fs_micro;
    sync.ratio_micro_per_macro = ratio;
    sync.offset_us = offset_us;           % placeholder, measure on rig
    sync.t_macro_s = (0:n_macro-1) / fs_macro;
    sync.t_micro_s = (0:n_micro-1) / fs_micro + offset_us * 1e-6;
    % Index of the coincident micro sample for each macro sample.
    sync.micro_index_for_macro = (0:n_macro-1) * ratio + 1;
    sync.max_alignment_error_us = 0;      % exact at 4:1, before offset

    fprintf(['[SIMULATED] Sync: %d macro @7.5k, %d micro @30k, ' ...
             'ratio %d:1, offset %g us (placeholder)\n'], ...
             n_macro, n_micro, ratio, offset_us);
end
