/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * P14 INSTRUCTOR MINIMUM STARTER — ns-3.48 (802.11ax EDCA/QoS).
 *
 * Baseline: QoS-capable AP, 10 QoS STAs, two LOGICAL UDP traffic
 * families on distinct destination ports (delay-sensitive and best-effort).
 * Both have default IP ToS; hence this does NOT YET demonstrate AC_VO,
 * MAC-queue selection or a QoS advantage. These belong to students.
 *
 * The instructor implements ONLY trafficMix=lightBE. Student tasks:
 * - ToS/user-priority -> EDCA Access Category mapping and trace evidence;
 * - trafficMix=heavyBE while keeping voice load unchanged;
 * - class-wise (voice/BE) throughput, delay and PDR, plus positive/edge tests.
 */
#include "ns3/applications-module.h"
#include "ns3/core-module.h"
#include "ns3/flow-monitor-module.h"
#include "ns3/internet-module.h"
#include "ns3/mobility-module.h"
#include "ns3/network-module.h"
#include "ns3/wifi-module.h"

#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

using namespace ns3;

namespace
{
bool
FileExists(const std::string& path)
{
    std::ifstream f(path);
    return f.good();
}

void
PlaceApAndStas(NodeContainer stations, NodeContainer accessPoint, double radius)
{
    constexpr double pi = 3.14159265358979323846;
    Ptr<ListPositionAllocator> staPositions = CreateObject<ListPositionAllocator>();
    for (uint32_t i = 0; i < stations.GetN(); ++i)
    {
        double angle = 2.0 * pi * i / stations.GetN();
        staPositions->Add(Vector{radius * std::cos(angle),
                                 radius * std::sin(angle), 1.0});
    }
    MobilityHelper staMobility;
    staMobility.SetPositionAllocator(staPositions);
    staMobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    staMobility.Install(stations);

    Ptr<ListPositionAllocator> apPositions = CreateObject<ListPositionAllocator>();
    apPositions->Add(Vector{0.0, 0.0, 1.5});
    MobilityHelper apMobility;
    apMobility.SetPositionAllocator(apPositions);
    apMobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    apMobility.Install(accessPoint);
}
} // namespace

int
main(int argc, char* argv[])
{
    std::string projectId{"P14"};
    std::string scenarioId{"lightBE-P0"};
    std::string modelLabel{"P0-textbook"};
    std::string trafficMix{"lightBE"};
    std::string standard{"ax"};
    std::string topology{"ring"};
    std::string apPlacement{"center"};
    std::string rateManager{"ideal"};
    std::string dataMode{"HeMcs4"};
    std::string outputCsv{"p14-starter.csv"};

    uint32_t nSta{10};
    uint32_t packetSize{1200};
    uint32_t seed{20261005};
    uint64_t run{1};
    double bandGHz{5.0};
    uint32_t channelWidthMHz{20};
    double distanceM{8.0};
    double referenceLossDb{46.427183};
    double referenceDistanceM{1.0};
    double pathLossExponent{2.0};
    double txPowerDbm{18.0};
    double offeredLoadMbpsPerSta{2.0};
    double simulationTimeS{10.0};

    CommandLine cmd(__FILE__);
    cmd.AddValue("projectId", "Project ID", projectId);
    cmd.AddValue("scenarioId", "Frozen P14 matrix case ID", scenarioId);
    cmd.AddValue("modelLabel", "P0/P1 label", modelLabel);
    cmd.AddValue("trafficMix", "lightBE baseline; heavyBE = student TODO", trafficMix);
    cmd.AddValue("standard", "Must be ax", standard);
    cmd.AddValue("bandGHz", "Must be 5GHz", bandGHz);
    cmd.AddValue("channelWidthMHz", "Must be 20MHz", channelWidthMHz);
    cmd.AddValue("nSta", "Number of stations (even)", nSta);
    cmd.AddValue("distanceM", "STA/AP horizontal radius (m)", distanceM);
    cmd.AddValue("referenceLossDb", "Band-specific 1m Friis loss", referenceLossDb);
    cmd.AddValue("referenceDistanceM", "Log-distance 1m reference", referenceDistanceM);
    cmd.AddValue("pathLossExponent", "P0=2 / P1=v2 median", pathLossExponent);
    cmd.AddValue("txPowerDbm", "Radio transmit power", txPowerDbm);
    cmd.AddValue("offeredLoadMbpsPerSta", "UDP Mbps per station (light baseline)", offeredLoadMbpsPerSta);
    cmd.AddValue("packetSize", "UDP payload packet size", packetSize);
    cmd.AddValue("simulationTimeS", "Application duration in seconds", simulationTimeS);
    cmd.AddValue("topology", "Must be ring", topology);
    cmd.AddValue("apPlacement", "Must be center", apPlacement);
    cmd.AddValue("rateManager", "Must be ideal", rateManager);
    cmd.AddValue("dataMode", "Unused by IdealWifiManager, retained in frozen matrix", dataMode);
    cmd.AddValue("seed", "ns-3 random seed", seed);
    cmd.AddValue("run", "ns-3 independent RNG run", run);
    cmd.AddValue("outputCsv", "Append to CSV", outputCsv);
    cmd.Parse(argc, argv);

    if (trafficMix != "lightBE")
    {
        NS_FATAL_ERROR("P14 student task: --trafficMix=heavyBE is NOT implemented "
                       "in the instructor minimum starter. Add a verified offered-"
                       "load change for BE only in your private project.");
    }
    if (projectId != "P14" || standard != "ax" ||
        std::abs(bandGHz - 5.0) > 1e-9 || channelWidthMHz != 20 ||
        topology != "ring" || apPlacement != "center" ||
        rateManager != "ideal" || nSta < 2 || nSta % 2 != 0 ||
        distanceM <= 0 || referenceDistanceM <= 0 ||
        pathLossExponent <= 0 || packetSize == 0 ||
        offeredLoadMbpsPerSta <= 0 || simulationTimeS <= 0)
    {
        NS_FATAL_ERROR("P14 frozen starter parameters invalid: ax 5GHz 20MHz, "
                       "even nSta, ring topology, positive traffic and channel values required");
    }

    RngSeedManager::SetSeed(seed);
    RngSeedManager::SetRun(run);

    NodeContainer sta;
    NodeContainer ap;
    sta.Create(nSta);
    ap.Create(1);
    PlaceApAndStas(sta, ap, distanceM);

    YansWifiChannelHelper channel;
    channel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel");
    channel.AddPropagationLoss("ns3::LogDistancePropagationLossModel",
                               "Exponent", DoubleValue(pathLossExponent),
                               "ReferenceDistance", DoubleValue(referenceDistanceM),
                               "ReferenceLoss", DoubleValue(referenceLossDb));
    YansWifiPhyHelper phy;
    phy.SetChannel(channel.Create());
    phy.Set("ChannelSettings", StringValue("{36, 20, BAND_5GHZ, 0}"));
    phy.Set("TxPowerStart", DoubleValue(txPowerDbm));
    phy.Set("TxPowerEnd", DoubleValue(txPowerDbm));

    WifiHelper wifi;
    wifi.SetStandard(WIFI_STANDARD_80211ax);
    wifi.SetRemoteStationManager("ns3::IdealWifiManager");

    WifiMacHelper mac;
    Ssid ssid("P14-QOS-BASELINE");
    mac.SetType("ns3::StaWifiMac",
                "Ssid", SsidValue(ssid),
                "QosSupported", BooleanValue(true),
                "ActiveProbing", BooleanValue(false));
    NetDeviceContainer staDev = wifi.Install(phy, mac, sta);
    mac.SetType("ns3::ApWifiMac",
                "Ssid", SsidValue(ssid),
                "QosSupported", BooleanValue(true),
                "EnableBeaconJitter", BooleanValue(true));
    NetDeviceContainer apDev = wifi.Install(phy, mac, ap);

    // Verify QoS capability; this is NOT proof of packet AC selection.
    for (uint32_t i = 0; i < staDev.GetN(); ++i)
    {
        Ptr<WifiNetDevice> d = DynamicCast<WifiNetDevice>(staDev.Get(i));
        NS_ABORT_MSG_UNLESS(d && d->GetMac()->GetQosSupported(),
                            "STA MAC must support QoS");
    }
    Ptr<WifiNetDevice> apWifi = DynamicCast<WifiNetDevice>(apDev.Get(0));
    NS_ABORT_MSG_UNLESS(apWifi && apWifi->GetMac()->GetQosSupported(),
                        "AP MAC must support QoS");

    NodeContainer all;
    all.Add(sta);
    all.Add(ap);
    InternetStackHelper internet;
    internet.Install(all);
    Ipv4AddressHelper addresses;
    addresses.SetBase("10.14.0.0", "255.255.255.0");
    addresses.Assign(staDev);
    Ipv4InterfaceContainer apIf = addresses.Assign(apDev);

    // Two LOGICAL traffic families are identified by distinct UDP ports.
    // Both currently use default ToS / same access category.
    // The STUDENT adds actual ToS->EDCA mapping, queue evidence and
    // per-class metrics. In particular "VOICE" below is not yet prioritized.
    constexpr uint16_t voicePort = 6000;
    constexpr uint16_t bePort = 6001;
    PacketSinkHelper voiceSink("ns3::UdpSocketFactory",
                               InetSocketAddress(Ipv4Address::GetAny(), voicePort));
    PacketSinkHelper beSink("ns3::UdpSocketFactory",
                            InetSocketAddress(Ipv4Address::GetAny(), bePort));
    ApplicationContainer sinks;
    sinks.Add(voiceSink.Install(ap.Get(0)));
    sinks.Add(beSink.Install(ap.Get(0)));
    sinks.Start(Seconds(0.5));
    sinks.Stop(Seconds(simulationTimeS + 2));

    ApplicationContainer sources;
    const DataRate offered(static_cast<uint64_t>(offeredLoadMbpsPerSta * 1e6));
    for (uint32_t i = 0; i < nSta; ++i)
    {
        const bool logicalVoice = (i < nSta / 2);
        const uint16_t port = logicalVoice ? voicePort : bePort;
        OnOffHelper source("ns3::UdpSocketFactory",
                           InetSocketAddress(apIf.GetAddress(0), port));
        source.SetAttribute("PacketSize", UintegerValue(packetSize));
        source.SetAttribute("DataRate", DataRateValue(offered));
        source.SetAttribute("OnTime",
                            StringValue("ns3::ConstantRandomVariable[Constant=1]"));
        source.SetAttribute("OffTime",
                            StringValue("ns3::ConstantRandomVariable[Constant=0]"));
        // No Tos attribute here BY DESIGN. Student must implement and
        // verify actual EDCA AC selection for logicalVoice versus BE.
        sources.Add(source.Install(sta.Get(i)));
    }
    sources.Start(Seconds(1.0));
    sources.Stop(Seconds(simulationTimeS + 1.0));

    FlowMonitorHelper flowHelper;
    Ptr<FlowMonitor> monitor = flowHelper.InstallAll();
    Simulator::Stop(Seconds(simulationTimeS + 2));
    Simulator::Run();
    monitor->CheckForLostPackets();

    Ptr<Ipv4FlowClassifier> classifier =
        DynamicCast<Ipv4FlowClassifier>(flowHelper.GetClassifier());
    const auto flows = monitor->GetFlowStats();
    uint64_t txPackets = 0;
    uint64_t rxPackets = 0;
    uint64_t rxBytes = 0;
    double delays = 0;
    std::vector<double> perFlowRates;
    for (const auto& [flowId, flow] : flows)
    {
        auto tuple = classifier->FindFlow(flowId);
        if (tuple.protocol != 17 || tuple.destinationAddress != apIf.GetAddress(0) ||
            (tuple.destinationPort != voicePort && tuple.destinationPort != bePort))
        {
            continue;
        }
        txPackets += flow.txPackets;
        rxPackets += flow.rxPackets;
        rxBytes += flow.rxBytes;
        delays += flow.delaySum.GetSeconds();
        perFlowRates.push_back(8.0 * flow.rxBytes / (simulationTimeS * 1e6));
    }

    const double throughput = rxBytes * 8.0 / (simulationTimeS * 1e6);
    const double pdr = txPackets > 0 ? 100.0 * rxPackets / txPackets : 0.0;
    const double delayMs = rxPackets > 0 ? 1000.0 * delays / rxPackets : 0.0;
    double fairness = 0;
    if (!perFlowRates.empty())
    {
        const double total = std::accumulate(perFlowRates.begin(), perFlowRates.end(), 0.0);
        double sq = 0;
        for (auto rate : perFlowRates)
        {
            sq += rate * rate;
        }
        if (sq > 0)
        {
            fairness = total * total / (perFlowRates.size() * sq);
        }
    }

    const bool exists = FileExists(outputCsv);
    std::ofstream csv(outputCsv, std::ios::app);
    if (!csv)
    {
        NS_FATAL_ERROR("Cannot write P14 starter CSV: " << outputCsv);
    }
    if (!exists)
    {
        csv << "project_id,scenario_id,model_label,standard,band_ghz,channel_width_mhz,"
               "topology,ap_placement,n_sta,distance_m,path_loss_exponent,reference_loss_db,"
               "tx_power_dbm,offered_load_mbps_per_sta,packet_size,enable_rts,rate_manager,"
               "data_mode,mobility_speed_mps,seed,run,simulation_time_s,"
               "aggregate_throughput_mbps,pdr_pct,mean_delay_ms,jain_fairness,"
               "traffic_mix,qos_supported,logical_voice_stas,logical_be_stas\n";
    }
    csv << std::fixed << std::setprecision(6)
        << projectId << ',' << scenarioId << ',' << modelLabel << ','
        << standard << ',' << bandGHz << ',' << channelWidthMHz << ','
        << topology << ',' << apPlacement << ',' << nSta << ',' << distanceM << ','
        << pathLossExponent << ',' << referenceLossDb << ','
        << txPowerDbm << ',' << offeredLoadMbpsPerSta << ','
        << packetSize << ',' << 0 << ',' << rateManager << ','
        << dataMode << ',' << 0 << ',' << seed << ',' << run << ','
        << simulationTimeS << ',' << throughput << ',' << pdr << ','
        << delayMs << ',' << fairness << ',' << trafficMix << ','
        << 1 << ',' << nSta / 2 << ',' << nSta / 2 << '\n';

    std::cout << "P14_BASELINE QoS-enabled AP and STAs, VOICE/BE logical UDP "
              << "only (NO TOS-to-AC mapping), STA=" << nSta
              << " n=" << pathLossExponent << " aggregate_IP_Mbps="
              << throughput << " PDR_pct=" << pdr << std::endl;
    Simulator::Destroy();
    return 0;
}
