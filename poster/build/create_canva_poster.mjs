import fs from "node:fs/promises";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const W = 4608;
const H = 3456;
const OUT = "poster/output/pokemon_showdown_meta_lab_canva_template.pptx";
const PREVIEW = "poster/output/pokemon_showdown_meta_lab_canva_template.png";

const C = {
  teal: "#105763", deep: "#09363D", cream: "#FFF8E7", red: "#D9283B",
  yellow: "#FFD84D", green: "#46D17D", ink: "#123F45", mint: "#CFE6C8",
  pale: "#EAF2DE", line: "#6C9E8C", white: "#FFFDF0"
};

const noLine = { style: "solid", fill: "none", width: 0 };
const line = (fill = C.line, width = 2) => ({ style: "solid", fill, width });

function box(slide, left, top, width, height, fill, radius = false, stroke = null, strokeWidth = 2) {
  return slide.shapes.add({
    geometry: radius ? "roundRect" : "rect",
    position: { left, top, width, height },
    fill,
    line: stroke ? line(stroke, strokeWidth) : noLine,
    ...(radius ? { borderRadius: "rounded-2xl" } : {})
  });
}

function text(slide, value, left, top, width, height, style = {}) {
  const shape = slide.shapes.add({ geometry: "textbox", position: { left, top, width, height }, fill: "none", line: noLine });
  shape.text = value;
  shape.text.style = {
    fontFamily: style.fontFamily || "Arial",
    fontSize: style.fontSize || "24pt",
    color: style.color || C.ink,
    bold: style.bold || false,
    italic: style.italic || false,
    alignment: style.alignment || "left",
    verticalAlignment: style.verticalAlignment || "top",
    ...(style.margin ? { margin: style.margin } : {})
  };
  return shape;
}

function circle(slide, left, top, size, fill, stroke = null) {
  return slide.shapes.add({ geometry: "ellipse", position: { left, top, width: size, height: size }, fill, line: stroke ? line(stroke, 3) : noLine });
}

function bar(slide, x, y, w, value, fill) {
  box(slide, x, y, w, 26, "#47786D", true);
  box(slide, x, y, w * value, 26, fill, true);
}

function addStep(slide, x, y, number, name, detail, red = false) {
  circle(slide, x, y, 72, red ? C.red : C.ink);
  text(slide, String(number), x, y + 12, 72, 44, { fontSize: "22pt", bold: true, color: C.cream, alignment: "center" });
  text(slide, name, x - 55, y + 92, 182, 34, { fontSize: "16pt", bold: true, color: C.ink, alignment: "center" });
  text(slide, detail, x - 60, y + 130, 192, 60, { fontSize: "14pt", color: C.ink, alignment: "center" });
}

async function writeBlob(path, blob) {
  await fs.writeFile(path, new Uint8Array(await blob.arrayBuffer()));
}

async function main() {
  const presentation = Presentation.create({ slideSize: { width: W, height: H } });
  const slide = presentation.slides.add();
  slide.background.fill = C.teal;

  // Cream reference-style left rail.
  box(slide, 0, 0, 1018, H, C.cream);
  box(slide, 990, 0, 28, H, C.red);
  circle(slide, 300, 160, 330, C.red, C.deep);
  box(slide, 300, 325, 330, 165, C.cream);
  text(slide, "META LAB", 145, 550, 640, 58, { fontFamily: "Courier New", fontSize: "31pt", bold: true, color: C.ink, alignment: "center" });
  text(slide, "SENIOR PROJECT", 145, 620, 640, 36, { fontFamily: "Courier New", fontSize: "18pt", bold: true, color: C.red, alignment: "center" });

  text(slide, "Introduction", 110, 820, 800, 60, { fontSize: "28pt", bold: true, color: C.ink });
  text(slide, "Public battle replays contain useful evidence, but raw logs are difficult to interpret. Meta Lab turns them into a player-focused report.", 110, 900, 790, 220, { fontSize: "20pt", color: C.ink });
  text(slide, "How It Works", 110, 1190, 800, 60, { fontSize: "28pt", bold: true, color: C.ink });
  text(slide, "• Collect public replays\n• Parse battles into team records\n• Store reproducible Parquet batches\n• Find patterns worth reviewing", 110, 1270, 800, 320, { fontSize: "20pt", color: C.ink });
  text(slide, "Quick Start", 110, 1700, 800, 60, { fontSize: "28pt", bold: true, color: C.ink });
  box(slide, 85, 1780, 850, 340, C.teal, true);
  text(slide, "showdown-meta-lab\n\nrun_replay_parser_cog\nrun_team_strategy_cog\nrun_metagame_brief_op", 125, 1840, 770, 250, { fontFamily: "Courier New", fontSize: "17pt", bold: true, color: C.cream });
  box(slide, 110, 2260, 800, 4, C.red);
  text(slide, "THE PROJECT PATH", 110, 2330, 800, 38, { fontFamily: "Courier New", fontSize: "17pt", bold: true, color: C.red });
  text(slide, "Replay\n→ Evidence\n→ Action", 110, 2400, 800, 250, { fontFamily: "Georgia", fontSize: "35pt", bold: true, color: C.ink });
  text(slide, "Public replays are a sample, not proof of causation.", 110, 2940, 800, 80, { fontSize: "18pt", color: C.ink });
  text(slide, "github.com/jonnboi13/showdown-cog-op", 110, 3290, 800, 50, { fontFamily: "Courier New", fontSize: "14pt", bold: true, color: C.ink });

  const x = 1110;
  const right = W - 110;
  const mainW = right - x;
  text(slide, "DATA UNIT // SHWD-09", x, 130, 900, 42, { fontFamily: "Courier New", fontSize: "16pt", bold: true, color: C.yellow });
  text(slide, "Pokemon Showdown", x, 245, 3100, 120, { fontFamily: "Georgia", fontSize: "62pt", bold: true, color: C.cream });
  text(slide, "Meta Lab", x, 380, 3000, 145, { fontFamily: "Georgia", fontSize: "78pt", bold: true, color: C.cream });
  text(slide, "Turn replay history into a next decision.", x, 585, 3000, 90, { fontFamily: "Georgia", fontSize: "36pt", bold: true, color: C.cream });
  text(slide, "Find the pattern. Inspect the evidence. Review the decision.", x, 700, 3000, 55, { fontSize: "21pt", color: C.mint });
  box(slide, x, 820, mainW, 5, C.yellow);

  // Main Player Coach exhibit.
  const coachY = 930;
  const coachH = 1080;
  box(slide, x, coachY, mainW, coachH, C.deep, true, C.yellow, 4);
  text(slide, "PLAYER COACH", x + 55, coachY + 45, 1000, 60, { fontSize: "32pt", bold: true, color: C.yellow });
  text(slide, "ILLUSTRATIVE PLAYER SNAPSHOT", right - 1000, coachY + 55, 900, 40, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.mint, alignment: "right" });
  text(slide, "NAPTY", x + 55, coachY + 150, 1000, 110, { fontSize: "54pt", bold: true, color: C.cream });
  text(slide, "What should this player review next?", x + 55, coachY + 270, 1600, 45, { fontSize: "22pt", color: C.mint });
  const cardGap = 28;
  const cardW = (mainW - 110 - cardGap) / 2;
  const cardY = coachY + 360;
  for (const [i, data] of [[0, ["WHERE LOSSES COME FROM", "FAST OFFENSE", "Highest opponent strategy loss rate", "LOSS RATE", "61.0%", 0.61, C.red]], [1, ["WHAT IS WORKING", "BALANCED", "Strongest repeated strategy", "WIN RATE", "68.0%", 0.68, C.green]]]) {
    const cx = x + 55 + i * (cardW + cardGap);
    box(slide, cx, cardY, cardW, 300, C.teal, true, C.line, 2);
    text(slide, data[0], cx + 35, cardY + 35, cardW - 70, 35, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.mint });
    text(slide, data[1], cx + 35, cardY + 85, cardW - 70, 70, { fontSize: "34pt", bold: true, color: C.cream });
    text(slide, data[2], cx + 35, cardY + 165, cardW - 70, 40, { fontSize: "18pt", color: C.mint });
    text(slide, `${data[3]}                         ${data[4]}`, cx + 35, cardY + 218, cardW - 70, 32, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.cream });
    bar(slide, cx + 35, cardY + 255, cardW - 70, data[5], data[6]);
  }
  text(slide, "POKEMON THAT BEAT THIS PLAYER MOST OFTEN", x + 55, coachY + 710, 1500, 36, { fontFamily: "Courier New", fontSize: "16pt", bold: true, color: C.mint });
  text(slide, "LOSS RATE WHEN OPPONENT USES IT", right - 1050, coachY + 710, 950, 36, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.mint, alignment: "right" });
  const rows = [["IRON TREADS", .66, "66% · 12/18"], ["LANDORUS-T", .58, "58% · 7/12"], ["HAXORUS", .5, "50% · 5/10"]];
  rows.forEach((r, i) => { const yy = coachY + 785 + i * 68; text(slide, r[0], x + 65, yy, 300, 32, { fontFamily: "Courier New", fontSize: "17pt", bold: true, color: C.cream }); bar(slide, x + 390, yy + 4, mainW - 650, r[1], C.red); text(slide, r[2], right - 250, yy, 190, 32, { fontFamily: "Courier New", fontSize: "16pt", bold: true, color: C.cream, alignment: "right" }); });
  box(slide, x + 55, coachY + 1000, mainW - 110, 60, C.yellow, true);
  text(slide, "ACTION: Review the matchups that repeatedly turn this player's teams into losses.", x + 85, coachY + 1012, mainW - 170, 36, { fontSize: "19pt", bold: true, color: C.deep });

  // Supporting visuals.
  const lowerY = 2140;
  const lowerH = 1130;
  const gap = 30;
  const pipeW = mainW * .55;
  const koW = mainW - pipeW - gap;
  box(slide, x, lowerY, pipeW, lowerH, C.cream, true, C.red, 4);
  text(slide, "PIPELINE", x + 45, lowerY + 45, 600, 55, { fontSize: "31pt", bold: true, color: C.ink });
  text(slide, "A daily process turns a changing public API into versioned evidence.", x + 45, lowerY + 130, pipeW - 90, 70, { fontSize: "21pt", color: C.ink });
  const stepStart = x + 70; const stepGap = (pipeW - 140) / 7;
  [["SEARCH","API"],["FETCH","JSON"],["PARSE","TEAMS"],["STORE","PARQUET"],["INDEX","MANIFEST"],["PUBLISH","RELEASE"],["QUERY","APP"]].forEach((v, i) => addStep(slide, stepStart + i * stepGap, lowerY + 340, i + 1, v[0], v[1], i === 0 || i === 5));
  box(slide, x + 45, lowerY + 650, pipeW - 90, 230, C.pale, true, C.line, 2);
  text(slide, "WHY THE MANIFEST MATTERS", x + 75, lowerY + 690, pipeW - 150, 35, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.red });
  text(slide, "It maps each match to its batch file, schema version, and enrichment status so the analysis can be traced back to evidence.", x + 75, lowerY + 745, pipeW - 150, 100, { fontSize: "20pt", color: C.ink });
  text(slide, "API → PARQUET → MANIFEST → RELEASE → DASHBOARD", x + 45, lowerY + 960, pipeW - 90, 42, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.ink });

  const koX = x + pipeW + gap;
  box(slide, koX, lowerY, koW, lowerH, C.cream, true, C.red, 4);
  text(slide, "FIRST-KO STUDY", koX + 40, lowerY + 45, koW - 80, 55, { fontSize: "30pt", bold: true, color: C.ink });
  text(slide, "Does taking the first knockout predict winning?", koX + 40, lowerY + 135, koW - 80, 90, { fontSize: "27pt", bold: true, color: C.ink });
  text(slide, "Association, not causation", koX + 40, lowerY + 250, koW - 80, 40, { fontFamily: "Courier New", fontSize: "15pt", bold: true, color: C.red });
  const chartX = koX + 75, chartY = lowerY + 410, chartW = koW - 150, chartH = 390;
  box(slide, chartX, chartY, chartW, chartH, C.pale, true);
  const pts = [[.1,.72],[.3,.58],[.5,.48],[.7,.55],[.9,.35]];
  // Keep the chart editable and export-safe. The points carry the trend; the
  // guide segments avoid negative line extents in PowerPoint export.
  for (let i = 0; i < pts.length - 1; i++) {
    const [a,b] = [pts[i],pts[i+1]];
    const x1=chartX+30+a[0]*(chartW-60), y1=chartY+40+a[1]*(chartH-80);
    const x2=chartX+30+b[0]*(chartW-60), y2=chartY+40+b[1]*(chartH-80);
    const left=Math.min(x1,x2), top=Math.min(y1,y2), width=Math.max(4,Math.abs(x2-x1));
    slide.shapes.add({ geometry: "line", position: { left, top, width, height: 4 }, line: line(C.red, 5), fill: "none" });
  }
  pts.forEach(([px,py]) => circle(slide, chartX+30+px*(chartW-60)-12, chartY+40+py*(chartH-80)-12, 24, C.red));
  text(slide, "SHORT", chartX + 35, chartY + chartH - 45, 150, 30, { fontSize: "15pt", color: C.ink });
  text(slide, "LONG", chartX + chartW - 150, chartY + chartH - 45, 115, 30, { fontSize: "15pt", color: C.ink, alignment: "right" });
  text(slide, "Battle length", chartX + chartW/2 - 100, chartY + chartH + 20, 200, 30, { fontSize: "15pt", bold: true, color: C.ink, alignment: "center" });
  text(slide, "The study separates first-KO outcomes, ties, no-KO finishes, and short-game uncertainty.", koX + 40, lowerY + 875, koW - 80, 110, { fontSize: "20pt", color: C.ink });

  text(slide, "Jonathan Oliphant · Evidence before explanation", x, 3375, 1700, 30, { fontFamily: "Courier New", fontSize: "14pt", bold: true, color: C.cream });
  text(slide, "48 × 36 IN · CANVA TEMPLATE", right - 800, 3375, 800, 30, { fontFamily: "Courier New", fontSize: "14pt", bold: true, color: C.cream, alignment: "right" });

  await fs.mkdir("poster/output", { recursive: true });
  await writeBlob(PREVIEW, await presentation.export({ slide, format: "png", scale: 0.25 }));
  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(OUT);
  console.log(OUT);
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
