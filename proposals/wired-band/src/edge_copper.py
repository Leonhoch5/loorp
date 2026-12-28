"""fills the copper areas again. rebuild.sh sets the edge distance in the project file to 0.35 mm for this step and to 0.30 afterwards: JLCPCB cuts the boards apart after
cheap assembly with 0.2 mm tolerance and advises more than 0.3 mm for copper and parts. usage: edge_copper.py board.kicad_pcb (KiCad python)"""
import pcbnew as pn,sys
def refill(b): pn.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__': b=pn.LoadBoard(sys.argv[1]); refill(b); pn.SaveBoard(sys.argv[1],b); print('copper areas filled, 0.35 mm to the edge')
