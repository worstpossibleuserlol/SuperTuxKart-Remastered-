#ifndef HEADER_MOBILE_FEATURE_PRESETS_HPP
#define HEADER_MOBILE_FEATURE_PRESETS_HPP

namespace MobileFeaturePresets
{
struct QuickRacePreset
{
    int laps;
    unsigned int total_karts;
};

inline bool getQuickRacePreset(int index, QuickRacePreset* out)
{
    if (out == nullptr)
        return false;

    switch (index)
    {
    case 0:
        *out = { 3, 4 };  // Sprint
        return true;
    case 1:
        *out = { 4, 8 };  // Classic
        return true;
    case 2:
        *out = { 8, 12 }; // Endurance
        return true;
    default:
        return false;
    }
}

inline int findQuickRacePreset(int laps, unsigned int total_karts)
{
    for (int index = 0; index < 3; index++)
    {
        QuickRacePreset preset;
        if (getQuickRacePreset(index, &preset) &&
            preset.laps == laps && preset.total_karts == total_karts)
            return index;
    }
    return -1;
}
} // namespace MobileFeaturePresets

#endif // HEADER_MOBILE_FEATURE_PRESETS_HPP
