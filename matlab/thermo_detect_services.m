function services = thermo_detect_services()
%THERMO_DETECT_SERVICES Device-substitute service discovery (SIMULATED data) (MATLAB Mobile safe).
%   Device substitute only, SIMULATED data. No hardware is probed, no network
%   call is made, and nothing here validates clinical safety.
%   external_actions_enabled = false.
%
%   Returns a struct array describing the emulated service topology:
%   PhysioD, Macro, Macro2+stim, Micro2, Analog + Digital I/O, Summit.
%   Rates follow the application pages: macro contacts 7.5 kS/s,
%   microwires 30 kS/s. Replace with measured values for real rigs.

    external_actions_enabled = false; %#ok<NASGU> % governance invariant

    services = struct( ...
        'name', {}, 'kind', {}, 'channels', {}, 'fs_hz', {}, ...
        'stim_capable', {}, 'status', {}, 'data_state', {});

    services(end+1) = mk('PhysioD',        'front_end', 16, 7500,  false);
    services(end+1) = mk('Macro',          'front_end', 32, 7500,  false);
    services(end+1) = mk('Macro2+stim',    'front_end', 32, 7500,  true);
    services(end+1) = mk('Micro2',         'front_end', 32, 30000, false);
    services(end+1) = mk('AnalogDigitalIO','io_sync',    8, 30000, false);
    services(end+1) = mk('Summit',         'processor',  0, 30000, false);

    fprintf('[SIMULATED] Discovered %d services (substitute registry, no hardware probed)\n', numel(services));
    for i = 1:numel(services)
        s = services(i);
        fprintf('  %-16s %-10s ch=%2d fs=%5d Hz stim=%d %s\n', ...
            s.name, s.kind, s.channels, s.fs_hz, s.stim_capable, s.status);
    end
end

function s = mk(name, kind, channels, fs_hz, stim_capable)
    s = struct('name', name, 'kind', kind, 'channels', channels, ...
        'fs_hz', fs_hz, 'stim_capable', stim_capable, ...
        'status', 'SIMULATED_DISCOVERED', 'data_state', 'SIMULATED');
end
