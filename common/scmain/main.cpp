// copyright QiStor 2022

#ifdef QUESTA
// Questa calls an sc_main compiled by sccom (common/systemc/questa/
// questa_sc_main.cpp), which calls this one.
#define sc_main a2c_sc_main
#endif
#include "systemc.h"
#include <boost/program_options.hpp>
#include <string>
#include <string_view>
#include <algorithm>
#include <random>
#include "logging.h"
#include <thread>
#include "randFactory.h"
#include <csignal>
#ifndef _WIN32
#include <sys/utsname.h>
#endif
#include <filesystem>
#include "instanceFactory.h"
#include "testBenchConfigFactory.h"
#include "synchLock.h"
#include "simController.h"
#include "testController.h"
#include "watchDog.h"
import a2c.endOfTest;

#ifdef VERILATOR
#include "verilated.h"
#include "vl_tracer.h"
#ifdef VL_COV
// coveragep() needs the full VerilatedCovContext; verilated.h only forward declares it.
#include "verilated_cov.h"
#include <cstdlib>
#include <unistd.h>
#endif
#endif

// Generated sc_pack and sc_unpack copy sc_bv data as 32-bit sc_digit words.
static_assert(sizeof(sc_dt::sc_digit) == 4, "generated sc_pack and sc_unpack assume 32-bit sc_digit words");

#ifdef VCS
extern "C" void VcsSetExitFunc(int (*)(int));

// A $finish during simulation exits through this handler without returning
// from sc_start, so final() never passes or fails the run and the summary
// never prints the reason. The handler logs it, its own or an earlier one.
static bool vcsSimRunning = false;

[[noreturn]] int exit_handler(int flag) {
    if (vcsSimRunning && errorCode::getExitCode() != 0) {
        if (errorCode::getExitCode() < 0) {
            errorCode::fail("simulation ended by $finish before the end of test");
        }
        logging::GetInstance().logPrintDirect(errorCode::getErrorString());
    }
    exit(errorCode::getExitCode());
}
#endif

static std::string VERSION = "build " __DATE__ " "  __TIME__;
static std::string COPYRIGHT = "Copyright QiStor, Inc. 2022-2024";
int try_sc_start(bool noLimit, const sc_time scMaxRunTime);
bool configureLogging(verbosity_e verbosity, std::vector<std::string> &blockVerbosity);
namespace po = boost::program_options;

void signalHandler(int signum) {
    std::cout << "Interrupt signal (" << signum << ") received." << std::endl;
    logging::GetInstance().statusPrint();
    logging::GetInstance().trackerDump();
    // Perform any necessary cleanup here
    // For example, close files, release resources, etc.
     // Exit the program
    exit(signum);
}

int sc_main(int argc, char* argv[])
{
#ifdef VERILATOR
    // Verilated RTL reads $test$plusargs and $value$plusargs from these args.
    Verilated::commandArgs(argc, argv);
#endif
    logging &lg = logging::GetInstance();
    // cmd line & config
    std::string logfile;
    bool unbufferedLogs = false;
    bool log = true;
    bool enableTimeStamp = false;
    std::vector<std::string> blockVerbosity;
    verbosity_e verbosity = VERBOSITY_MEDIUM;
    verbosity_e instVerbosity = VERBOSITY_UNKNOWN;
    std::string verbosityStr;
    std::string instVerbosityStr;
    verbosity_e tempVerbosity = VERBOSITY_UNKNOWN;
    std::string testBenchName;
    std::shared_ptr<testBenchConfigBase> testBench;
    std::string configFile;
    std::vector<std::string> selectedTests;
    bool listTests = false;
    std::filesystem::path execPath{argv[0]};
    std::string execName = execPath.filename().string();
#ifdef VCS
    VcsSetExitFunc(exit_handler);
#endif
#if defined(VCS) || defined(XCELIUM) || defined(QUESTA)
    // VCS, Xcelium and Questa root every SystemC instance under sc_main.
    synchLockFactoryRegistery::getInstance().setHierarchyPrefix("sc_main");
#endif

#ifdef VERILATOR
    vl_tracer *vlTracer;
#endif
    try
    {
        // Stage 1: Parse only testBench name
        po::options_description stage1Options{"Command"};
        stage1Options.add_options()
            ("help,h", "Help screen")
            ("testBench", po::value<std::string>(&testBenchName), "Test bench selection")
            ("subargs", po::value<std::vector<std::string> >(), "Arguments for command");

        // With a named --testBench every positional word goes to subargs, so the value word
        // in --test beta reaches stage 2.
        bool namedTestBench = std::any_of(argv + 1, argv + argc, [](const char* arg) {
            std::string_view a{arg};
            return a == "--testBench" || a.starts_with("--testBench=");
        });
        po::positional_options_description pos;
        if (!namedTestBench) {
            pos.add("testBench", 1);
        }
        pos.add("subargs", -1);

        po::variables_map vm;

        // No prefix guessing, or --test would be read as --testBench.
        po::parsed_options parsed1 = po::command_line_parser(argc, argv).
            options(stage1Options).
            style(po::command_line_style::default_style & ~po::command_line_style::allow_guessing).
            positional(pos).
            allow_unregistered().
            run();

        // Store Stage 1 results
        po::store(parsed1, vm);
        po::notify(vm);

        std::cout << "TestBench Selected: " << testBenchName << "\n";
        testBench = testBenchConfigFactory::createTestBench(testBenchName);
        if (!testBench) {
            std::cout << "Invalid testBench selected\n";
            return 1;
        }

        // Stage 2: Parse remaining options
        po::options_description allOptions{"All Options"};
        testBench->addProgramOptions(allOptions);
        simController::addProgramOptions(allOptions);

        po::options_description logging{"Logging"};
        logging.add_options()
            ("log", po::value<std::string>(&logfile)->default_value("")->implicit_value(execName + ".log"), "Log file")
            ("config", po::value<std::string>(&configFile)->default_value( testBenchName + ".cfg"), "Config file")
            ("enableTimeStamp", po::bool_switch(&enableTimeStamp)->default_value(false), "Enable logging of timestamp")
            ("verbosity", po::value<std::string>(&verbosityStr)->default_value(""), "verbosity")
            ("instVerbosity", po::value<std::string>(&instVerbosityStr)->default_value(""), "vlInst verbosity")
            ("unbufferedLogs",  po::bool_switch(&unbufferedLogs)->default_value(false), "flush every log write immediately");
        allOptions.add(logging);

        po::options_description tests{"Tests"};
        tests.add_options()
            ("test", po::value<std::vector<std::string>>(&selectedTests)->composing(), "Run only this test; repeatable, runs in the testbench's order")
            ("listTests", po::bool_switch(&listTests)->default_value(false), "Print the testbench's test names and exit");
        allOptions.add(tests);

        po::options_description fileOptions{"File"};
        fileOptions.add_options()
            ("blockVerbosity", po::value<std::vector<std::string>>(&blockVerbosity)->multitoken()->composing(), "allow the verbosity of debug to change per block");

        // Stage 2 re-parses stage 1's unrecognized and positional words, except the testBench name.
        std::erase_if(parsed1.options, [](const po::option& o) { return o.string_key == "testBench"; });
        std::vector<std::string> opts = po::collect_unrecognized(parsed1.options, po::include_positional);
#ifdef VCS
        // simv hands sc_main its own options too. Those a coverage run adds
        // (SIMULATOR_INTEGRATION.md section 9.15) each take one value.
        for (auto it = opts.begin(); it != opts.end();) {
            if (*it == "-cm" || *it == "-cm_dir" || *it == "-cm_name") {
                it = opts.erase(it, it + std::min<std::ptrdiff_t>(2, opts.end() - it));
            } else {
                ++it;
            }
        }
#endif
        po::store(po::command_line_parser(opts).options(allOptions).run(), vm);

        if (vm.count("config"))
        {
            po::options_description configFileOptions;
            configFileOptions.add(allOptions).add(fileOptions);
            std::ifstream ifs{vm["config"].as<std::string>().c_str()};
            if (ifs) {
                po::store(po::parse_config_file(ifs, configFileOptions), vm);
            }
        }
        notify(vm);
        // Set before the testbench can call set_test_names, from handleProgramOptions or createTestBench.
        testController::GetInstance().select_tests(selectedTests);
        if (!testBench->handleProgramOptions(vm)) {
            return(2);
        }
        if (!simController::handleProgramOptions(vm)) {
            return(2);
        }
        if (!simController::handleTestBenchParams(vm, testBench)) {
            return(2);
        }
        // Table showing how log levels and Verbosity Levels are handled
        // The verblevel is mapped directly onto a log level.
        // Default verbosity level is 2(HIGH) which equates to anything of log level normal (or higher)
        // will be logged
        //
        //Log Level          ------------------ Verbosity Level -------------------
        //                   LOW(0)          MEDIUM(1)      HIGH(2)         FULL(3)
        //LOG_ALWAYS (0)     Printed         Printed        Printed         Printed
        //LOG_IMPORTANT (1)  Not Printed     Printed        Printed         Printed
        //LOG_NORMAL (2)     Not Printed     Not Printed    Printed         Printed
        //LOG_DEBUG (3)      Not Printed     Not Printed    Not Printed     Printed

        if (!verbosityStr.empty())
        {
            if ((tempVerbosity = lg.verbosityDecode(verbosityStr)) != VERBOSITY_UNKNOWN) {
                verbosity = tempVerbosity;
            } else {
                std::cerr << "Invalid verbosity '" << verbosityStr << "'. Valid values: " << lg.verbosityNames() << std::endl;
                return(2);
            }
        }
        if (!instVerbosityStr.empty())
        {
            if ((tempVerbosity = lg.verbosityDecode(instVerbosityStr)) != VERBOSITY_UNKNOWN) {
                instVerbosity = tempVerbosity;
            } else {
                std::cerr << "Invalid instVerbosity '" << instVerbosityStr << "'. Valid values: " << lg.verbosityNames() << std::endl;
                return(2);
            }
        }
        if (vm.count("help")) {
            std::cout << "Help for testbench:" << testBenchName << '\n';
            std::cout << allOptions << '\n';
            std::cout << "Config file only options\n";
            std::cout << fileOptions << '\n';
            return(2);
        }
        if (!configureLogging(verbosity, blockVerbosity)) {
            return(2);
        }

        logfile = vm["log"].as<std::string>();
        if (logfile.compare("") == 0)
        {
            log = false;
        }

    }
    catch (const po::error &ex)
    {
        std::cerr << ex.what() << '\n' << errorCode::getErrorString() << std::endl;
        return(2);
    }
    std::ofstream logOut;
    auto cout_buff = std::cout.rdbuf();
    auto cerr_buff = std::cerr.rdbuf();

    if (log) {
        std::cout << "Logging redirected to: " << logfile << endl;
        logOut.open(logfile);
        std::cout.rdbuf(logOut.rdbuf()); // redirect stdout to log
        std::cerr.rdbuf(logOut.rdbuf()); // redirect stderr to log
    }
    if (unbufferedLogs) {
        std::cout  << std::unitbuf;   // turn on “flush on every <<”
        std::cerr  << std::unitbuf;
    }
    // Build & copyright info
    {
        std::string logHeaderStr;
        std::string sysInfoStr;
#ifndef _WIN32
        struct utsname unameData;
        uname(&unameData);
        sysInfoStr = std::string(unameData.sysname) + "/" + std::string(unameData.machine);
#else
        sysInfoStr = "Windows/x86_64";
#endif
        sysInfoStr += std::string(", SystemC ") + sc_core::sc_release();
        logHeaderStr = "\n" + testBenchName + " " + VERSION + " (" + sysInfoStr + ") " + COPYRIGHT + "\n";
        std::cout << logHeaderStr << std::endl;
    }

    std::cout << "Cmd line: ";
    for(auto i = 0; i < argc; i++) {
        std::cout << argv[i] << " ";
    }
    std::cout << endl;

    std::cout << "Seed: 0x" << std::hex << randFactory::gSeed << std::dec << endl;
    signal(SIGINT, signalHandler);
    signal(SIGTERM, signalHandler);
    // If a valid verilated instance is provided from command line, register with factory

    lg.setTimeStampPrint(enableTimeStamp);
    // declare and initialize tasks

#if defined(VERILATOR)
    if(simController::vlTrace) {
        vlTracer = new vl_tracer("vlTracer");
    }
#endif


    const bool testBenchCreated = testBench->createTestBench();
    // The testbench has declared its tests and nothing has simulated yet.
    if (testBenchCreated && (listTests || !selectedTests.empty())) {
        // Only the branches that print and return go back to the console; a
        // valid --test simulates and keeps the --log redirect.
        auto restoreConsole = [&]() {
            std::cout.rdbuf(cout_buff);
            std::cerr.rdbuf(cerr_buff);
        };
        testController &controller = testController::GetInstance();
        const std::list<std::string> &declared = controller.declared_test_names();
        if (declared.empty()) {
            restoreConsole();
            std::cerr << "Testbench " << testBenchName << " does not declare its tests with testController::set_test_names, so --test and --listTests have nothing to select" << std::endl;
            return(2);
        }
        if (listTests) {
            restoreConsole();
            for (const auto &name : declared) {
                std::cout << name << '\n';
            }
            return(0);
        }
        for (const auto &name : selectedTests) {
            if (std::find(declared.begin(), declared.end(), name) == declared.end()) {
                std::string valid;
                for (const auto &declaredName : declared) {
                    valid += (valid.empty() ? "" : ", ") + declaredName;
                }
                restoreConsole();
                std::cerr << "Invalid test '" << name << "'. Valid tests: " << valid << std::endl;
                return(2);
            }
        }
    }
    // In a testbench that uses add_test, a test without a body is either an
    // old-style thread's or one that nothing runs, which the run never completes.
    if (testBenchCreated && testController::GetInstance().uses_add_test()) {
        const std::vector<std::string> missing = testController::GetInstance().tests_without_body();
        if (!missing.empty()) {
            std::string names;
            for (const auto &name : missing) {
                names += (names.empty() ? "" : ", ") + name;
            }
            std::cout << "WARNING: no add_test or ADD_TEST runs these tests from set_test_names: " << names
                      << ". Each needs an old-style register_test_name thread. Otherwise the run never completes that test. If --scTimeLimit, a watchdog or another voter ends the run, final() fails. If none does, the run hangs." << std::endl;
        }
    }

    // General framework startup process: after simController::startupDelay of
    // simulation time, allow end-of-test to latch. This runs for EVERY project
    // (independent of the watchDog and of the ascari/aura startupPhase voters),
    // so an end-of-test cannot latch during startup before all voters have
    // registered. startupDelay is a bounded sc_time, so this always fires and
    // cannot hang a project. Spawned during elaboration, before any sc_start.
    sc_spawn([]() {
        wait(simController::startupDelay);
        endOfTestState::GetInstance().setStartupComplete();
    });

    // Watchdog for every run: stall detection once all enablers vote it on,
    // and the no-terminator check.
    sc_spawn([]() { watchDogHandler(); });

    std::stringstream exitMsg;
    //std::cout << instanceFactory::dumpInstances();
    // Validate the instance hierarchy registration immediately after top is constructed
    std::string vlInst = simController::vlInst;
    if(vlInst != "" && !instanceFactory::getInstance(vlInst)) {
        errorCode::fail("Primary instance not found");
        goto exit_goto;
    }
    if (!testBenchCreated) {
        // The exit path below prints exitMsg, not errorCode's string.
        errorCode::fail("Testbench construction failed");
        exitMsg << errorCode::getErrorString() << endl;
        goto exit_goto;
    }
#ifdef VCS
    vcsSimRunning = true;
#endif
    if (try_sc_start(false, SC_ZERO_TIME) != 0) {
        goto exit_goto;
    }
#ifdef QUESTA
    // vopt runs sc_main to elaborate the topology and its sc_start returns at
    // once; the elaboration ends here, as xmelab's does with its exception.
    // cout and cerr leave logOut first, as at exit_goto.
    if (mti_IsVoptMode()) {
        std::cout.rdbuf(cout_buff);
        std::cerr.rdbuf(cerr_buff);
        return 0;
    }
#endif
    simController::setTimingMode();
    if (instVerbosity != VERBOSITY_UNKNOWN) {
        instanceFactory::setLogging(instVerbosity);
    }
    if (vlInst != "" && simController::vlTandem) {
        std::cout << "Synchlock Report. SynchLocks associated with " << vlInst << '\n';
        std::cout << synchLockFactoryRegistery::getInstance().dumpInstanceLocks(vlInst);
    }

    simController::advanceStartupPhase("main"); // get our vote in

#if defined(VERILATOR)
    if(simController::vlTrace) {
        std::shared_ptr<blockBase> dut_wrp;
        std::string traceInst = vlInst;
        if(simController::vlTandem) traceInst.append(".verif");
        dut_wrp = std::dynamic_pointer_cast<blockBase>(instanceFactory::getInstance(traceInst));
        dut_wrp->vl_trace(vlTracer->m_tfp, 3);
        vlTracer->open_trace();
    }
#endif
    while (simController::getStartupPhase() < STARTUP_SIMSTART) {
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    testBench->beforeFullSim();
    // start simulation
    if ( simController::maxRuntimeUS ) {
        sc_time scMaxRunTime = sc_time(simController::maxRuntimeUS, SC_US);
        try_sc_start(false, scMaxRunTime);
    } else {
        try_sc_start(true, SC_ZERO_TIME);
    }
#ifdef VCS
    vcsSimRunning = false;
#endif
#if defined(VERILATOR)
    if(simController::vlTrace) {
        vlTracer->close_trace();
    }
#endif

#if defined(VERILATOR) and defined(VL_COV)
    if (vlInst != "" ) {
        // regrLauncher names each run's directory in RL_RUN_DIR, so the runs of a
        // parallel regression do not share one file. A second Verilated binary in
        // the same run writes coverage_<pid>.dat beside the first. Outside the
        // launcher the file stays build/coverage.dat.
        std::filesystem::path covFile = "build/coverage.dat";
        if (const char* runDir = std::getenv("RL_RUN_DIR"); runDir != nullptr && *runDir != '\0') {
            covFile = std::filesystem::path(runDir) / "coverage.dat";
            if (std::filesystem::exists(covFile)) {
                covFile.replace_filename("coverage_" + std::to_string(::getpid()) + ".dat");
            }
        }
        Verilated::threadContextp()->coveragep()->write(covFile.string());
    }
#endif

    logging::GetInstance().final();
    testBench->final();
    exitMsg << lg.report();
    exitMsg << errorCode::getErrorString() << endl;
    testBench->exitSummary();
    //cleanup original output buffs
exit_goto:
    std::cout << exitMsg.str(); // output to log
    std::cout.rdbuf(cout_buff);
    std::cerr.rdbuf(cerr_buff);
    // repeat for console
    std::cout << exitMsg.str();
    int exit_code = errorCode::getExitCode();
    if( exit_code !=0 ) std::cout << "exit code : " << exit_code << " " << endl;

    return(exit_code);
}


bool configureLogging(verbosity_e verbosity, std::vector<std::string> &blockVerbosity)
{
    logging &lg = logging::GetInstance();
    lg.setDefaultVerbosity(verbosity);
    // logging setup
    if (blockVerbosity.size())
    {
        for(auto dbgModule: blockVerbosity)
        {
            size_t equalsPos = dbgModule.find(' ');
            if (equalsPos != std::string::npos && equalsPos > 0 && equalsPos < dbgModule.size() - 1) {
                std::string moduleName = dbgModule.substr(0, equalsPos);
                std::string verbosityStr = dbgModule.substr(equalsPos + 1);
                verbosity_e blockLevel = lg.verbosityDecode(verbosityStr);
                if (blockLevel == VERBOSITY_UNKNOWN) {
                    std::cerr << "Invalid block verbosity '" << verbosityStr << "' (" << moduleName << "). Valid values: " << lg.verbosityNames() << std::endl;
                    return false;
                }
                lg.addBlock(moduleName, blockLevel);
            }
        }
    }
    return true;
}

int try_sc_start(bool noLimit, const sc_time scMaxRunTime)
{
    std::string simEnd;
    bool isEnumeration = false;
    auto start = std::chrono::system_clock::now();
    if (noLimit ) {
        std::cout << "===== Simulation Start =====" << endl;
        simEnd = "===== Simulation End =====";
    } else if (scMaxRunTime != SC_ZERO_TIME) {
        std::cout << "Simulation Time Limit: " << scMaxRunTime << endl;
        simEnd = "===== Simulation End =====";
    } else {
        isEnumeration = true;
        std::cout << "Simulation Enumeration" << endl;
        simEnd = "Enumeration End";
    }
    int exit_code = 0;
    try {
        if (noLimit) {
            sc_start();
            exit_code = errorCode::getExitCode();
        } else {
            sc_start(scMaxRunTime);
            // Return with error status code if simulation limit is reached before expected end
            if (!isEnumeration && sc_time_stamp() >= scMaxRunTime) {
                simEnd = "Simulation has reached the maximum specified time limit !!!";
                errorCode::fail(simEnd);
            }
            exit_code = (isEnumeration) ? 0 : errorCode::getExitCode();
        }
        std::cout << simEnd << endl;
#ifdef XCELIUM
    // xmelab ends the elaboration-time run of sc_main with this exception.
    } catch (xmsc_elab_exception&) {
        throw;
#endif
    } catch (std::exception& e) {
        std::cout << std::string("Caught exception ")+e.what() << endl;
        errorCode::fail("Caught exception during simulation.");
        exit_code = 1;
    } catch (...) {
        std::cout << "Caught exception during simulation." << endl;
        errorCode::fail("Caught exception during simulation.");
        exit_code = 1;
    }//endtry
    if (!isEnumeration)
    {
        auto end = std::chrono::system_clock::now();
        std::chrono::duration<double> elapsed_seconds = end - start;
        std::stringstream exitMsg;
        if (errorCode::getExitCode() > 0) {
            exitMsg << errorCode::getErrorString() << "; ";
        }
        exitMsg << "elapsed time: " << elapsed_seconds.count() << "s " << "sc_timestamp: " << sc_time_stamp();
        errorCode::setErrorString(exitMsg.str());
    }
    return exit_code;
}
