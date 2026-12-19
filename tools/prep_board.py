"""Reset a board for a fresh layout pass and apply the board spec.
Usage: python3 prep_board.py <board.kicad_pcb> [--keep-copper]
- removes all tracks, vias and copper zones (rule areas / keep-outs stay)
- sets the uvt fab rules: 4/4 mil, via 12/24 mil (through only), 20 mil copper to edge."""
import sys, pcbnew
fn = sys.argv[1]
b = pcbnew.LoadBoard(fn)
MIL = lambda v: pcbnew.FromMM(v * 0.0254)
ds = b.GetDesignSettings()
ds.m_TrackMinWidth = MIL(4)
ds.m_MinClearance = MIL(4)
ds.m_ViasMinSize = MIL(24)
ds.m_MinThroughDrill = MIL(12)
ds.m_ViasMinAnnularWidth = MIL(6)
ds.m_CopperEdgeClearance = MIL(20)
ds.m_HoleClearance = MIL(8)
ds.m_HoleToHoleMin = MIL(10)
ds.m_MicroViasMinSize = MIL(24)
ds.m_MicroViasMinDrill = MIL(12)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(MIL(4)); nc.SetTrackWidth(MIL(4))
nc.SetViaDiameter(MIL(24)); nc.SetViaDrill(MIL(12))
# track width / via presets for the router menus
tw = ds.m_TrackWidthList; tw.clear()
for w in (0, 4, 6, 8, 10, 15, 20, 30):
    tw.append(MIL(w))
vl = ds.m_ViasDimensionsList; vl.clear()
vl.append(pcbnew.VIA_DIMENSION(0, 0)); vl.append(pcbnew.VIA_DIMENSION(MIL(24), MIL(12)))
if "--keep-copper" not in sys.argv:
    rm = [z for z in b.Zones() if not z.GetIsRuleArea()]
    for z in rm:
        b.Remove(z)
    for t in list(b.GetTracks()):
        b.Remove(t)
b.Save(fn)
b = pcbnew.LoadBoard(fn); print("prepared", fn, "tracks", len(b.GetTracks()), "zones", b.GetAreaCount(), "clearance mm", pcbnew.ToMM(b.GetDesignSettings().m_NetSettings.m_DefaultNetClass.GetClearance()))
