#include <cassert>
#include <iostream>

#if __has_include("realistic_mode.hpp")
#include "realistic_mode.hpp"

int main()
{
    using RealisticMode::DrivingMode;
    using RealisticMode::TrackCondition;

    assert(static_cast<int>(DrivingMode::ARCADE) == 0);
    assert(static_cast<int>(DrivingMode::REALISTIC) == 1);
    assert(static_cast<int>(TrackCondition::NORMAL) == 0);
    assert(static_cast<int>(TrackCondition::WET) == 1);
    assert(static_cast<int>(TrackCondition::RAINY) == 2);

    assert(RealisticMode::sanitizeDrivingMode(0) == DrivingMode::ARCADE);
    assert(RealisticMode::sanitizeDrivingMode(1) == DrivingMode::REALISTIC);
    assert(RealisticMode::sanitizeDrivingMode(-1) == DrivingMode::ARCADE);
    assert(RealisticMode::sanitizeDrivingMode(99) == DrivingMode::ARCADE);

    assert(RealisticMode::sanitizeTrackCondition(0) == TrackCondition::NORMAL);
    assert(RealisticMode::sanitizeTrackCondition(1) == TrackCondition::WET);
    assert(RealisticMode::sanitizeTrackCondition(2) == TrackCondition::RAINY);
    assert(RealisticMode::sanitizeTrackCondition(-1) == TrackCondition::NORMAL);
    assert(RealisticMode::sanitizeTrackCondition(99) == TrackCondition::NORMAL);

    assert(RealisticMode::shouldUseRealisticMode(DrivingMode::REALISTIC, false, true));
    assert(!RealisticMode::shouldUseRealisticMode(DrivingMode::REALISTIC, true, true));
    assert(!RealisticMode::shouldUseRealisticMode(DrivingMode::REALISTIC, false, false));
    assert(!RealisticMode::shouldUseRealisticMode(DrivingMode::ARCADE, false, true));

    std::cout << "Realistic mode config contract: PASS\n";
    return 0;
}
#else
int main()
{
    std::cerr << "Realistic mode config helper is not implemented yet\n";
    return 1;
}
#endif
