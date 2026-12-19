"""OOXML 스키마 순서대로 pPr, rPr, tblPr, tcPr, trPr 자식 정렬(Word가 파일을 깨진 것으로 보지 않게)."""
from docx.oxml.ns import qn
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
ORD={
 'pPr':'pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange',
 'rPr':'rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath',
 'tblPr':'tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription',
 'tcPr':'cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark',
 'trPr':'cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden',
 'sectPr':'headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid printerSettings',
 'pBdr':'top left bottom right between bar',
 'tblBorders':'top left start bottom right end insideH insideV',
 'tcBorders':'top left start bottom right end insideH insideV tl2br tr2bl',
}
ORD={k:{t:i for i,t in enumerate(v.split())} for k,v in ORD.items()}
def fix(root):
    n=0
    for name,order in ORD.items():
        for e in root.iter(W+name):
            kids=list(e)
            # 같은 태그 중복이면 마지막 것만 남김(rPr의 spacing 등)
            seen={}
            for k in kids:
                seen[k.tag]=k
            keep=[k for k in kids if seen[k.tag] is k]
            srt=sorted(keep,key=lambda k:order.get(k.tag.replace(W,''),999))
            if srt!=kids:
                for k in kids: e.remove(k)
                for k in srt: e.append(k)
                n+=1
    return n
def fix_doc(doc):
    n=fix(doc.element)+fix(doc.styles.element)
    for s in doc.sections:
        for part in (s.header, s.footer):
            n+=fix(part._element)
    return n
