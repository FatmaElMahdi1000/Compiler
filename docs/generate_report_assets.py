import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def box(ax, xy, w, h, text, color='#E8F1FF', edge='#3B82F6'):
    x,y = xy
    patch = FancyBboxPatch((x,y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                           linewidth=1.5, edgecolor=edge, facecolor=color)
    ax.add_patch(patch)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=9, wrap=True)

def arrow(ax, start, end, text=None):
    ax.annotate('', xy=end, xytext=start, arrowprops=dict(arrowstyle='->', lw=1.5, color='#374151'))
    if text:
        mx,my = (start[0]+end[0])/2, (start[1]+end[1])/2
        ax.text(mx+0.02, my+0.02, text, fontsize=8, color='#374151')

# Diagram 1: Full project workflow
fig, ax = plt.subplots(figsize=(13, 7))
ax.set_xlim(0, 13)
ax.set_ylim(0, 7)
ax.axis('off')
ax.set_title('Mini Compiler - Full Project Workflow (Pipeline)', fontsize=14, fontweight='bold')

box(ax,(0.3,5.2),2.2,0.9,'User / Frontend\n(public/index.html)\nEnter C source code','#F3F4F6','#6B7280')
box(ax,(3.2,5.2),2.2,0.9,'Next.js API\nPOST /api/v1/lexer\n(sourceCode)','#EEF2FF','#6366F1')
box(ax,(6.1,5.2),2.2,0.9,'Lexer/Scanner\nLexerService ->\nlexerImpl.scan()','#ECFDF5','#10B981')
box(ax,(9.0,5.2),2.2,0.9,'DB (PostgreSQL)\nlexical_definitions\nScanner_Result','#FEF3C7','#F59E0B')

box(ax,(3.2,3.2),2.2,0.9,'POST /api/v1/parser\n(tokens from scanner)','#EEF2FF','#6366F1')
box(ax,(6.1,3.2),2.2,0.9,'Parser\nParserService.parseTokens()\nCFG + LMD derivation','#ECFDF5','#10B981')

box(ax,(3.2,1.2),2.2,0.9,'POST /api/v1/semantic\n(tokens from scanner)','#EEF2FF','#6366F1')
box(ax,(6.1,1.2),2.2,0.9,'Semantic Analyzer\nSemanticService.analyze()\nRules + symbol table','#ECFDF5','#10B981')

box(ax,(9.0,2.7),2.8,1.9,'Frontend Displays Results\n• Tokens + Lexical Errors\n• Symbol Table\n• Derivation Steps / Syntax Errors\n• Semantic Errors / Symbols','#F3F4F6','#6B7280')

arrow(ax,(2.5,5.65),(3.2,5.65),'source code')
arrow(ax,(5.4,5.65),(6.1,5.65))
arrow(ax,(8.3,5.65),(9.0,5.65),'defs / save scan')
arrow(ax,(9.0,5.55),(8.3,5.55),'definitions')
arrow(ax,(7.2,5.2),(7.2,4.6))
ax.text(7.3,4.8,'tokens, errors, symbols',fontsize=8)
arrow(ax,(7.2,4.4),(5.4,3.75))
arrow(ax,(3.2,3.65),(2.0,3.65))
arrow(ax,(2.0,3.65),(2.0,5.2))
ax.text(0.7,4.4,'tokens',fontsize=8)
arrow(ax,(5.4,3.65),(6.1,3.65))
arrow(ax,(8.3,3.65),(9.0,3.65),'parse result')
arrow(ax,(7.2,3.2),(7.2,2.4))
ax.text(7.3,2.8,'tokens',fontsize=8)
arrow(ax,(7.2,2.2),(5.4,1.65))
arrow(ax,(5.4,1.65),(6.1,1.65))
arrow(ax,(8.3,1.65),(9.2,2.7),'semantic result')
arrow(ax,(10.4,4.6),(10.4,5.2))

ax.text(0.3,0.3,'Key rule: Parser consumes tokens produced by the scanner (pipeline).',fontsize=9,style='italic')
plt.tight_layout()
plt.savefig('docs/workflow-full.png', dpi=180, bbox_inches='tight')
plt.close()

# Diagram 2: Lexer module workflow
fig, ax = plt.subplots(figsize=(13, 5.5))
ax.set_xlim(0, 13)
ax.set_ylim(0, 5.5)
ax.axis('off')
ax.set_title('Lexer / Scanner Module Workflow (and relation to Lexical Definitions)', fontsize=14, fontweight='bold')

box(ax,(0.2,3.8),2.0,0.9,'Source Code\n(from API request)','#F3F4F6','#6B7280')
box(ax,(2.8,3.8),2.2,0.9,'POST /api/v1/lexer\nroute.ts\n(validates input)','#EEF2FF','#6366F1')
box(ax,(5.6,3.8),2.2,0.9,'LexerService.scan()\n(application)\n1) repo.scan()\n2) repo.saveScan()','#DBEAFE','#3B82F6')
box(ax,(8.4,3.8),2.4,0.9,'lexerImpl (Drizzle Repo)\nscan() + saveScan()\n(infrastructure)','#ECFDF5','#10B981')
box(ax,(11.0,3.8),1.8,0.9,'DB\nScanner_Result','#FEF3C7','#F59E0B')

box(ax,(8.4,1.8),2.4,1.0,'Lexical Definitions Module\ncreateDefinitionService()\ngetDefinitions() from DB\n(fallback to built-in C rules)','#FEF3C7','#F59E0B')
box(ax,(5.2,1.2),3.0,1.5,'Scanner logic (scan)\n• regex tokenization\n• match DB definitions\n• fallback C keywords/operators\n• classify literals/identifiers\n• collect errors + symbol table','#F0FDF4','#22C55E')
box(ax,(0.8,1.4),2.8,1.1,'Output\n{ tokens[], errors[], symbols[] }\nreturned to frontend','#F3F4F6','#6B7280')

arrow(ax,(2.2,4.25),(2.8,4.25))
arrow(ax,(5.0,4.25),(5.6,4.25))
arrow(ax,(7.8,4.25),(8.4,4.25))
arrow(ax,(10.8,4.25),(11.0,4.25),'save result')
arrow(ax,(9.6,3.8),(9.6,2.8),'uses definitions')
arrow(ax,(8.4,2.3),(8.2,2.3))
arrow(ax,(6.7,2.7),(6.7,3.8))
arrow(ax,(5.2,2.0),(3.6,2.0))
arrow(ax,(2.2,1.95),(2.8,3.8))

plt.tight_layout()
plt.savefig('docs/workflow-lexer.png', dpi=180, bbox_inches='tight')
plt.close()

print('diagrams ok')
