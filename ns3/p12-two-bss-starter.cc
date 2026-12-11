/*
 * SPDX-License-Identifier: GPL-2.0-only
 *
 * P12 instructor MINIMUM starter, ns-3.48.
 * Two co-channel, independent infrastructure BSSs sharing the same
 * YansWifiChannel. Association, UDP uplink and baseline aggregate CSV.
 *
 * STUDENT WORK NOT IMPLEMENTED:
 * - --channelPlan=separate requires channel/PHY reconfiguration by students;
 * - real association verification / per-BSS throughput and PDR;
 * - regression tests for those new features.
 *
 * Only the 'same' baseline is functional. Do not present this as complete P12.
 */
#include "ns3/applications-module.h"
#include "ns3/core-module.h"
#include "ns3/flow-monitor-module.h"
#include "ns3/internet-module.h"
#include "ns3/mobility-module.h"
#include "ns3/network-module.h"
#include "ns3/wifi-module.h"

#include <algorithm>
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
FileExists(const std::string& filename)
{
    std::ifstream f(filename);
    return f.good();
}

void
SetStaticPositions(NodeContainer stations,
                   Ptr<Node> accessPoint,
                   double centerX,
                   double stationRadius)
{
    MobilityHelper mobility;
    Ptr<ListPositionAllocator> positions = CreateObject<ListPositionAllocator>();
    constexpr double pi = 3.14159265358979323846;
    // Both BSSs are deliberately close enough to contend on a shared channel.
    for (uint32_t i = 0; i < stations.GetN(); ++i)
    {
        double angle = (2 * pi * i) / stations.GetN();
        positions->Add(Vector{centerX + stationRadius * std::cos(angle),
                              stationRadius * std::sin(angle), 1.0});
    }
    mobility.SetPositionAllocator(positions);
    mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    mobility.Install(stations);

    MobilityHelper apMobility;
    Ptr<ListPositionAllocator> apPosition = CreateObject<ListPositionAllocator>();
    apPosition->Add(Vector{centerX, 0.0, 1.5});
    apMobility.SetPositionAllocator(apPosition);
    apMobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
    NodeContainer onlyAp;
    onlyAp.Add(accessPoint);
    apMobility.Install(onlyAp);
}

} // namespace

int
main(int argc, char* argv[])
{
    std::string projectId{"P12"};
    std::string scenarioId{"same-P0"};
    std::string modelLabel{"P0-textbook"};
    std::string channelPlan{"same"};
    std::string standard{"ax"};
    std::string topology{"ring"};
    std::string apPlacement{"center"};
    std::string rateManager{"ideal"};
    std::string dataMode{"HeMcs4"};
    std::string outputCsv{"p12-starter.csv"};

    uint32_t nSta{10}; // TOTAL across two BSSs, split equally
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
    cmd.AddValue("scenarioId", "Frozen P12 matrix scenario ID", scenarioId);
    cmd.AddValue("modelLabel", "P0/P1 model label", modelLabel);
    cmd.AddValue("channelPlan", "same baseline; separate is STUDENT TODO", channelPlan);
    cmd.AddValue("standard", "Must be ax", standard);
    cmd.AddValue("bandGHz", "Must be 5.0", bandGHz);
    cmd.AddValue("channelWidthMHz", "Must be 20", channelWidthMHz);
    cmd.AddValue("nSta", "Total stations; must be even", nSta);
    cmd.AddValue("distanceM", "STA distance from each AP", distanceM);
    cmd.AddValue("referenceLossDb", "Band-specific 1m Friis reference loss", referenceLossDb);
    cmd.AddValue("referenceDistanceM", "Log-distance reference in m", referenceDistanceM);
    cmd.AddValue("pathLossExponent", "P0 or v2 P1", pathLossExponent);
    cmd.AddValue("txPowerDbm", "Radio TX power", txPowerDbm);
    cmd.AddValue("offeredLoadMbpsPerSta", "UDP application load per station", offeredLoadMbpsPerSta);
    cmd.AddValue("packetSize", "UDP application packet size", packetSize);
    cmd.AddValue("simulationTimeS", "UDP active duration", simulationTimeS);
    cmd.AddValue("topology", "Must be ring", topology);
    cmd.AddValue("apPlacement", "Must be center", apPlacement);
    cmd.AddValue("rateManager", "Must be ideal", rateManager);
    cmd.AddValue("dataMode", "Unused with ideal rate manager", dataMode);
    cmd.AddValue("seed", "ns-3 RNG seed", seed);
    cmd.AddValue("run", "ns-3 RNG run", run);
    cmd.AddValue("outputCsv", "Append baseline CSV row", outputCsv);
    cmd.Parse(argc, argv);

    if (channelPlan != "same")
    {
        NS_FATAL_ERROR("P12 student task: --channelPlan=separate is NOT implemented in the "
                       "instructor minimum starter. Implement and test separate-channel "
                       "configuration in your private project code.");
    }
    if (projectId != "P12" || standard != "ax" || bandGHz != 5.0 ||
        channelWidthMHz != 20 || topology != "ring" || apPlacement != "center" ||
        rateManager != "ideal" || nSta < 2 || (nSta % 2 != 0) ||
        distanceM <= 0 || referenceDistanceM <= 0 || pathLossExponent <= 0 ||
        simulationTimeS <= 0 || offeredLoadMbpsPerSta <= 0 || packetSize == 0)
    {
        NS_FATAL_ERROR("P12 minimum starter accepts frozen 802.11ax 5GHz/20MHz ring "
                       "same-channel matrix with even nSta and positive input parameters");
    }

    RngSeedManager::SetSeed(seed);
    RngSeedManager::SetRun(run);

    NodeContainer apA;
    NodeContainer apB;
    NodeContainer staA;
    NodeContainer staB;
    apA.Create(1);
    apB.Create(1);
    staA.Create(nSta / 2);
    staB.Create(nSta / 2);

    // Intentionally nearby APs. Same channel object == co-channel energy
    // and contention can affect both BSSs; separate independent channels
    // are deliberately NOT implemented by the instructor.
    SetStaticPositions(staA, apA.Get(0), 0.0, distanceM);
    SetStaticPositions(staB, apB.Get(0), 12.0, distanceM);

    YansWifiChannelHelper channel;
    channel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel");
    channel.AddPropagationLoss("ns3::LogDistancePropagationLossModel",
                               "Exponent",
                               DoubleValue(pathLossExponent),
                               "ReferenceDistance",
                               DoubleValue(referenceDistanceM),
                               "ReferenceLoss",
                               DoubleValue(referenceLossDb));
    Ptr<YansWifiChannel> sharedChannel = channel.Create();

    YansWifiPhyHelper phy;
    phy.SetChannel(sharedChannel);
    phy.Set("ChannelSettings", StringValue("{36, 20, BAND_5GHZ, 0}"));
    phy.Set("TxPowerStart", DoubleValue(txPowerDbm));
    phy.Set("TxPowerEnd", DoubleValue(txPowerDbm));

    WifiHelper wifi;
    wifi.SetStandard(WIFI_STANDARD_80211ax);
    wifi.SetRemoteStationManager("ns3::IdealWifiManager");

    WifiMacHelper mac;
    // Two nearby APs must not emit perfectly synchronized beacons. Random\n    // beacon jitter avoids an artificial repeated beacon collision in P1.\n    Ssid ssidA("P12-BSS-A");
    mac.SetType("ns3::StaWifiMac",
                "Ssid", SsidValue(ssidA),
                "ActiveProbing", BooleanValue(false));
    NetDeviceContainer staDevicesA = wifi.Install(phy, mac, staA);
    mac.SetType("ns3::ApWifiMac", "Ssid", SsidValue(ssidA),
                "EnableBeaconJitter", BooleanValue(true));
    NetDeviceContainer apDeviceA = wifi.Install(phy, mac, apA);

    Ssid ssidB("P12-BSS-B");
    mac.SetType("ns3::StaWifiMac",
                "Ssid", SsidValue(ssidB),
                "ActiveProbing", BooleanValue(false));
    NetDeviceContainer staDevicesB = wifi.Install(phy, mac, staB);
    mac.SetType("ns3::ApWifiMac", "Ssid", SsidValue(ssidB),
                "EnableBeaconJitter", BooleanValue(true));
    NetDeviceContainer apDeviceB = wifi.Install(phy, mac, apB);

    NodeContainer allNodes;
    allNodes.Add(staA);
    allNodes.Add(staB);
    allNodes.Add(apA);
    allNodes.Add(apB);
    InternetStackHelper internet;
    internet.Install(allNodes);

    Ipv4AddressHelper ipv4;
    ipv4.SetBase("10.12.1.0", "255.255.255.0");
    ipv4.Assign(staDevicesA);
    Ipv4InterfaceContainer apIfA = ipv4.Assign(apDeviceA);
    ipv4.SetBase("10.12.2.0", "255.255.255.0");
    ipv4.Assign(staDevicesB);
    Ipv4InterfaceContainer apIfB = ipv4.Assign(apDeviceB);

    const uint16_t portA = 5000;
    const uint16_t portB = 5001;
    PacketSinkHelper sinkHelperA("ns3::UdpSocketFactory",
                                 InetSocketAddress(Ipv4Address::GetAny(), portA));
    PacketSinkHelper sinkHelperB("ns3::UdpSocketFactory",
                                 InetSocketAddress(Ipv4Address::GetAny(), portB));
    ApplicationContainer sinks;
    sinks.Add(sinkHelperA.Install(apA.Get(0)));
    sinks.Add(sinkHelperB.Install(apB.Get(0)));
    sinks.Start(Seconds(0.5));
    sinks.Stop(Seconds(simulationTimeS + 2.0));

    const DataRate perStaRate(static_cast<uint64_t>(offeredLoadMbpsPerSta * 1e6));
    ApplicationContainer sources;
    auto installUplink = [&](const NodeContainer& staNodes, Ipv4Address destination, uint16_t port)
    {
        for (uint32_t i = 0; i < staNodes.GetN(); ++i)
        {
            OnOffHelper onoff("ns3::UdpSocketFactory",
                             InetSocketAddress(destination, port));
            onoff.SetAttribute("PacketSize", UintegerValue(packetSize));
            onoff.SetAttribute("DataRate", DataRateValue(perStaRate));
            onoff.SetAttribute("OnTime", StringValue("ns3::ConstantRandomVariable[Constant=1]"));
            onoff.SetAttribute("OffTime", StringValue("ns3::ConstantRandomVariable[Constant=0]"));
            sources.Add(onoff.Install(staNodes.Get(i)));
        }
    };
    installUplink(staA, apIfA.GetAddress(0), portA);
    installUplink(staB, apIfB.GetAddress(0), portB);
    sources.Start(Seconds(1.0));
    sources.Stop(Seconds(1.0 + simulationTimeS));

    FlowMonitorHelper flowHelper;
    Ptr<FlowMonitor> monitor = flowHelper.InstallAll();
    Simulator::Stop(Seconds(simulationTimeS + 2.0));
    Simulator::Run();
    monitor->CheckForLostPackets();

    // Instructor's aggregate-only baseline; per-BSS metrics and association
    // proofs belong to the students' own implementation.
    Ptr<Ipv4FlowClassifier> classifier =
        DynamicCast<Ipv4FlowClassifier>(flowHelper.GetClassifier());
    const auto stats = monitor->GetFlowStats();
    uint64_t txPackets = 0;
    uint64_t rxPackets = 0;
    uint64_t rxBytes = 0;
    double delaySeconds = 0;
    std::vector<double> perFlowMbps;
    for (const auto& [flowId, s] : stats)
    {
        auto tuple = classifier->FindFlow(flowId);
        const bool flowA = (tuple.protocol == 17 &&
                            tuple.destinationAddress == apIfA.GetAddress(0) &&
                            tuple.destinationPort == portA);
        const bool flowB = (tuple.protocol == 17 &&
                            tuple.destinationAddress == apIfB.GetAddress(0) &&
                            tuple.destinationPort == portB);
        if (!flowA && !flowB)
        {
            continue;
        }
        txPackets += s.txPackets;
        rxPackets += s.rxPackets;
        rxBytes += s.rxBytes;
        delaySeconds += s.delaySum.GetSeconds();
        perFlowMbps.push_back((s.rxBytes * 8.0) / (simulationTimeS * 1e6));
    }

    const double throughput = (rxBytes * 8.0) / (simulationTimeS * 1e6);
    const double pdr = txPackets > 0 ? (100.0 * rxPackets / txPackets) : 0;
    const double delayMs = rxPackets > 0 ? (1000.0 * delaySeconds / rxPackets) : 0;

    double fairness = 0;
    if (!perFlowMbps.empty())
    {
        double sum = std::accumulate(perFlowMbps.begin(), perFlowMbps.end(), 0.0);
        double squares = 0;
        for (auto v : perFlowMbps)
        {
            squares += v * v;
        }
        if (squares > 0)
        {
            fairness = sum * sum / (perFlowMbps.size() * squares);
        }
    }

    const bool existed = FileExists(outputCsv);
    std::ofstream output(outputCsv, std::ios::app);
    if (!output)
    {
        NS_FATAL_ERROR("Cannot write P12 starter CSV: " << outputCsv);
    }
    if (!existed)
    {
        output << "project_id,scenario_id,model_label,standard,band_ghz,channel_width_mhz,"
                  "topology,ap_placement,n_sta,distance_m,path_loss_exponent,reference_loss_db,"
                  "tx_power_dbm,offered_load_mbps_per_sta,packet_size,enable_rts,rate_manager,"
                  "data_mode,mobility_speed_mps,seed,run,simulation_time_s,aggregate_throughput_mbps,"
                  "pdr_pct,mean_delay_ms,jain_fairness,channel_plan\n";
    }
    output << std::fixed << std::setprecision(6)
           << projectId << ',' << scenarioId << ',' << modelLabel << ','
           << standard << ',' << bandGHz << ',' << channelWidthMHz << ','
           << topology << ',' << apPlacement << ',' << nSta << ',' << distanceM << ','
           << pathLossExponent << ',' << referenceLossDb << ',' << txPowerDbm << ','
           << offeredLoadMbpsPerSta << ',' << packetSize << ','
           << 0 << ',' << rateManager << ',' << dataMode << ',' << 0 << ','
           << seed << ',' << run << ',' << simulationTimeS << ','
           << throughput << ',' << pdr << ',' << delayMs << ',' << fairness << ','
           << channelPlan << '\n';
    std::cout << "P12_BASELINE same-channel BSS=2 STA=" << nSta
              << " AP-A=" << apDeviceA.Get(0)->GetAddress()
              << " AP-B=" << apDeviceB.Get(0)->GetAddress()
              << " n=" << pathLossExponent << " throughput_Mbps=" << throughput
              << " PDR_pct=" << pdr << '\n';
    Simulator::Destroy();
    return 0;
}
