"""Run KiCad DRC on a board and print error counts by type. Usage: python3 drc.py <board.kicad_pcb> [report]"""
import sys, re, collections, pcbnew
fn = sys.argv[1]; rpt = sys.argv[2] if len(sys.argv) > 2 else fn.replace(".kicad_pcb", "-drc.rpt")
b = pcbnew.LoadBoard(fn)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.WriteDRCReport(b, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
t = open(rpt).read()
c = collections.Counter(re.findall(r'^\[(\w+)\]:.*\n.*Severity: error', t, re.M))
u = re.search(r'Found (\d+) unconnected', t)
print(fn.split("/")[-1], "errors:", dict(c.most_common()), "| unconnected:", u.group(1) if u else 0)
