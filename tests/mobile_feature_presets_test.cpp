#include <cassert>
#include <iostream>

#include "mobile_feature_presets.hpp"

int main()
{
    using MobileFeaturePresets::QuickRacePreset;

    QuickRacePreset preset{};
    assert(MobileFeaturePresets::getQuickRacePreset(0, &preset));
    assert(preset.laps == 3 && preset.total_karts == 4);

    assert(MobileFeaturePresets::getQuickRacePreset(1, &preset));
    assert(preset.laps == 4 && preset.total_karts == 8);

    assert(MobileFeaturePresets::getQuickRacePreset(2, &preset));
    assert(preset.laps == 8 && preset.total_karts == 12);

    assert(!MobileFeaturePresets::getQuickRacePreset(-1, &preset));
    assert(!MobileFeaturePresets::getQuickRacePreset(3, &preset));
    assert(!MobileFeaturePresets::getQuickRacePreset(0, nullptr));

    assert(MobileFeaturePresets::findQuickRacePreset(3, 4) == 0);
    assert(MobileFeaturePresets::findQuickRacePreset(4, 8) == 1);
    assert(MobileFeaturePresets::findQuickRacePreset(8, 12) == 2);
    assert(MobileFeaturePresets::findQuickRacePreset(4, 4) == -1);

    std::cout << "Mobile feature preset contract: PASS\n";
    return 0;
}
