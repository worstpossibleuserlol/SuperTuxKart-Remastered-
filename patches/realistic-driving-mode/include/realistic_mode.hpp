#ifndef HEADER_REALISTIC_MODE_HPP
#define HEADER_REALISTIC_MODE_HPP

namespace RealisticMode
{
    enum class DrivingMode : int
    {
        ARCADE = 0,
        REALISTIC = 1
    };

    enum class TrackCondition : int
    {
        NORMAL = 0,
        WET = 1,
        RAINY = 2
    };

    inline DrivingMode sanitizeDrivingMode(int value)
    {
        return value == static_cast<int>(DrivingMode::REALISTIC)
            ? DrivingMode::REALISTIC : DrivingMode::ARCADE;
    }

    inline TrackCondition sanitizeTrackCondition(int value)
    {
        switch (value)
        {
            case static_cast<int>(TrackCondition::WET):
                return TrackCondition::WET;
            case static_cast<int>(TrackCondition::RAINY):
                return TrackCondition::RAINY;
            default:
                return TrackCondition::NORMAL;
        }
    }

    inline bool shouldUseRealisticMode(DrivingMode mode,
                                       bool is_networking,
                                       bool is_supported_race_mode)
    {
        return mode == DrivingMode::REALISTIC && !is_networking &&
               is_supported_race_mode;
    }
}

#endif // HEADER_REALISTIC_MODE_HPP
