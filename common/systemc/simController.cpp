//copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "q_assert.h"

#include "simController.h"
#include <set>
#include "instanceFactory.h"
#include "workerThread.h"
#include "watchDog.h" 

std::string simController::testBenchName;
std::string simController::vlInst; 
std::string simController::vlType; 
bool simController::vlTandem; 
bool simController::vlTrace; 
bool simController::tandemStatusFatal;
// Margin the status tee level window adds to --delay. Nothing at run time gives
// the tee a clock period, so this is a fixed allowance for a registered RTL
// output that lands a clock after the model's write: one clock at 10 MHz or faster.
static constexpr uint64_t TANDEM_LEVEL_MARGIN_NS = 100;
uint64_t simController::tandemLevelWindowNs = TANDEM_LEVEL_MARGIN_NS;
sc_time simController::scMaxRunTime;  
sc_time simController::startupDelay = sc_time(1, SC_NS);
uint64_t simController::startupDelayns;
sc_time simController::watchdogTimeout;
uint64_t simController::delayNSec; 
timedDelayMode simController::delayMode;
float simController::maxRuntimeUS;
volatile startupPhaseEnum simController::startupPhase = STARTUP_PRE_SIM;
std::atomic<int> simController::startupCounter = 0;
int simController::startupVoters = 0;
bool simController::configDone = false;

bool simController::handleProgramOptions(po::variables_map &vm)
{
    // handle seed
    if (vm.count("seed")) {
        std::string seed_str = vm["seed"].as<std::string>();
        try {
            randFactory::setSeed(std::stoul(seed_str, nullptr, 0));
        } catch(std::invalid_argument&) {
            if ( seed_str == "random" ) {
                std::random_device rd;
                randFactory::setSeed(rd());
            } else {
                cout << "Invalid seed format" << endl;
                return(false);
            }
        }
    }
    if (vm.count("delayMode")) {
        static const std::map<std::string, timedDelayMode> delayModeMap = {
            {"fixedInit", timedDelayMode::TIMED_DELAY_FIXED_INIT},
            {"randInit", timedDelayMode::TIMED_DELAY_RAND_INIT},
            {"randFull", timedDelayMode::TIMED_DELAY_RAND_FULL}
        };
        auto it = delayModeMap.find(vm["delayMode"].as<std::string>());
        if (it != delayModeMap.end()) {
            delayMode = it->second;
        } else {
            cout << "Invalid delayMode value specified" << endl;
            return(false);
        }
    } else {
        delayMode = timedDelayMode::TIMED_DELAY_FIXED_INIT;
    }
    #ifndef A2CPRO
    Q_ASSERT_CTX_NODUMP(vlTandem == false, "simController", "Tandem mode not supported");
    #endif

    startupDelay = sc_time(static_cast<double>(startupDelayns), SC_NS); //this is the simulation time delay between worker threads and systemC

    uint64_t nsec = 0;
    if (vm.count("delay")) nsec = vm["delay"].as<uint64_t>();
    // --delay skews the primary's outputs by up to the delay, so the window covers it
    if (!vm.count("tandemLevelWindow")) tandemLevelWindowNs = nsec + TANDEM_LEVEL_MARGIN_NS;
    if (vlInst != "" ) {
        if (vlTandem) {
            instanceFactory::registerInstance(vlInst, "tandem");
            instanceFactory::setInstanceFactoryMode(INSTANCE_FACTORY_PRIMARY_TYPE, vlType);
        } else {
            instanceFactory::registerInstance(vlInst, vlType);
        }
        // scale the watchdog timeout based on the delay mode
        if (nsec > 0) {
            watchDog::timeout = watchDog::timeout * nsec;
        } else if (vlType == "verif") {
            watchDog::timeout = watchDog::timeout * 5;
        }
    } else if (nsec > 0) {
        watchDog::timeout = watchDog::timeout * nsec;
    }
    cout << "Watchdog timeout: " << watchDog::timeout << endl;


    return true;
}
bool simController::addProgramOptions(po::options_description &options)
{
    options.add_options()
        ("vlInst", po::value<std::string>(&vlInst), "Primary Instance Hierarchy")
        ("vlType", po::value<std::string>(&vlType)->default_value("verif"), "Primary Instance object type")
        ("vlTandem", po::bool_switch(&vlTandem), "Primary instance in tandem mode")
        ("vlTrace", po::bool_switch(&vlTrace)->default_value(false), "Enable VCD trace dump")
        ("tandemStatusFatal", po::bool_switch(&tandemStatusFatal), "Fail the run on a status tee data mismatch")
        ("tandemLevelWindow", po::value<uint64_t>(&tandemLevelWindowNs), "Longest time in nsec a status tee's two sides may differ (default: --delay plus 100)")
        ("delay", po::value<uint64_t>(&delayNSec), "Set delay in nsec for named instance or all")
        ("delayMode", po::value<std::string>(), "Set delay mode for named instance [fixedInit, randInit, randFull]")
        ("scTimeLimit", po::value<float>(&maxRuntimeUS)->default_value(0.0), "SystemC time limit (in microseconds)")
        ("startupDelay", po::value<uint64_t>(&startupDelayns)->default_value(100), "simulation startup delay in ns")
        ("seed", po::value<std::string>(), "Random Number Generator Seed")
        ("param", po::value<std::vector<std::string>>()->composing(), "Parameter in the form key,value. Multiple --param options allowed");
    return true;
}

void simController::setTimingMode(void)
{
    if (vlInst != "" ) {
        if (delayNSec > 0) {
            instanceFactory::setTimed(delayNSec, false, delayMode);
        }
    } else if (delayNSec > 0) {
        instanceFactory::setTimed(delayNSec, true, delayMode);
    }
}

void simController::advanceStartupPhase(std::string name) 
{
    static logging &log_ = logging::GetInstance();
    log_.logDirect( std::string("advanceStartupPhase ") + name + " phase:" + std::to_string(startupPhase) + " count:" + std::to_string(startupCounter) );
    startupCounter++;
    if (startupCounter>=startupVoters)
    {
        startupPhase = (startupPhaseEnum)(startupPhase + 1);
        workerFactory::notifyAll();
        startupCounter = 0;
    }
}

bool simController::handleTestBenchParams(po::variables_map &vm, std::shared_ptr<testBenchConfigBase> testBench)
{
    if (vm.count("param")) {
        auto paramStrings = vm["param"].as<std::vector<std::string>>();
        std::set<std::string> seenKeys;
        for (const auto &entry : paramStrings) {
            auto pos = entry.find(',');
            if (pos == std::string::npos) {
                std::cerr << "Invalid parameter format: " << entry << ". use key,value\n";
                return false;
            }
            std::string key = entry.substr(0, pos);
            std::string value = entry.substr(pos + 1);
            if (!seenKeys.insert(key).second) {
                std::cerr << "Invalid parameter: " << key << " is given more than once\n";
                return false;
            }
            if (!testBench->isValidParam(key)) {
                std::string validKeys;
                for (const auto &name : testBench->getParamNames()) {
                    validKeys += (validKeys.empty() ? "" : ", ") + name;
                }
                std::cerr << "Invalid parameter: " << key << ". Valid parameters: "
                          << (validKeys.empty() ? "(none registered)" : validKeys) << "\n";
                return false;
            }
            // the registered value is both the default and the maximum
            uint64_t maxVal = testBench->getParam(key);
            if (maxVal == 0) {
                std::cerr << "Invalid parameter: " << key << " is registered with maximum value 0 and cannot be set\n";
                return false;
            }
            if (value.empty()) {
                std::cerr << "Invalid parameter: " << key << " has no value. use key,value\n";
                return false;
            }
            if (value.find_first_not_of("0123456789") != std::string::npos) {
                std::cerr << "Invalid parameter value: " << key << ". '" << value << "' is not a non-negative integer\n";
                return false;
            }
            try {
                uint64_t val = std::stoull(value);
                if (val > maxVal) {
                    std::cerr << "Invalid parameter value: " << key << ". Value " << val << " exceeds maximum value " << maxVal << "\n";
                    return false;
                }
                testBench->setParam(key, val);
                std::cout << "Parameter " << key << " set to " << val << std::endl;
            }
            catch (const std::exception &ex) {
                std::cerr << "Error converting parameter value for " << key << ": " << ex.what() << "\n";
                return false;
            }
        }
    }
    return true;
}