"""Builds the 5-minute data story: slides (PNG), narration script, subtitles (.srt) and a captioned draft video.
Story data comes from the churn analysis project (Lesson 62): data/segment_churn.csv, data/revenue_scenarios.csv
"""
import os, re, subprocess, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/truetype/liberation/"
for f in ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"):
    fm.fontManager.addfont(FD + f)
plt.rcParams["font.family"] = "Liberation Sans"
BG, INK, MUTE, RED, GREY, BLUE, GREEN = "#fbfbfd", "#1c2333", "#667085", "#e5484d", "#c9cfdd", "#3b6cf6", "#12805c"
SRC = "Source: IBM Telco customer churn sample dataset, 7,032 customers"
seg = pd.read_csv("data/segment_churn.csv"); rev = pd.read_csv("data/revenue_scenarios.csv")
def rate(f, l): return float(seg[(seg.factor == f) & (seg.level == l)]["churn_rate_%"].iloc[0])
def cust(f, l): return int(seg[(seg.factor == f) & (seg.level == l)]["customers"].iloc[0])
auto = seg[(seg.factor == "PaymentMethod") & seg.level.str.contains("automatic")]
auto_rate = round(100 * auto.churned.sum() / auto.customers.sum(), 1)
r12 = rev[rev.months_retained == 12].set_index(rev[rev.months_retained == 12].scenario.str[0])
A_rev, B_rev, A_n = int(r12.loc["A", "revenue_saved"]), int(r12.loc["B", "revenue_saved"]), int(r12.loc["A", "customers_saved"])

def canvas(bg=BG):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 192); ax.set_ylim(0, 108); ax.axis("off")
    return fig, ax
def head(ax, title, n):
    ax.text(7, 101, title, fontsize=40, fontweight="bold", color=INK, va="top", linespacing=1.15)
    ax.text(7, 17.5, SRC, fontsize=15, color=MUTE); ax.text(185, 17.5, f"{n} / 8", fontsize=15, color=MUTE, ha="right")
def chart_axes(fig):
    a = fig.add_axes([0.08, 0.27, 0.84, 0.46]); a.set_facecolor(BG)
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    a.spines["bottom"].set_color(GREY); a.tick_params(axis="x", labelsize=24, length=0, colors=INK); a.set_yticks([])
    return a
def bars(a, labels, vals, colors, fmt="{:.1f}%", ymax=None, width=.6):
    b = a.bar(labels, vals, color=colors, width=width)
    for r, v in zip(b, vals): a.text(r.get_x() + r.get_width() / 2, v + max(vals) * .02, fmt.format(v), ha="center", fontsize=32, fontweight="bold", color=INK)
    a.set_ylim(0, ymax or max(vals) * 1.25)
def note(a, text, xy, xytext, color=RED):
    a.annotate(text, xy=xy, xytext=xytext, fontsize=24, color=color, fontweight="bold", ha="center",
               arrowprops=dict(arrowstyle="-|>", color=color, lw=2.5), linespacing=1.3)

slides = []
def slide(duration_hint, narration):
    def deco(fn): slides.append({"fn": fn, "text": " ".join(narration.split())}); return fn
    return deco

@slide(0, "Imagine you run a shop, and every month one in four of your customers walks out and never comes back. "
          "That is what is happening in this telecom customer data, a public dataset that mirrors a problem many subscription businesses share. "
          "Today I will show you who is leaving, why they leave, and what a small, targeted change could be worth. "
          "At the end, I will ask you for one decision.")
def s1():
    fig, ax = canvas("#0f1420")
    ax.text(10, 70, "Why are we losing\n1 in 4 customers?", fontsize=84, fontweight="bold", color="white", va="center", linespacing=1.1)
    ax.text(10, 42, "A 5-minute data story for the leadership team", fontsize=34, color="#a9b4cf")
    ax.text(10, 28, "Ram Prasadh  ·  Data analytics portfolio", fontsize=24, color="#7f8bab")
    ax.add_patch(plt.Rectangle((0, 0), 2.2, 108, color=RED)); return fig

@slide(0, "First, the context. Churn simply means a customer who stops paying us. We looked at 7,032 customers. Of those, 1,869 left. That is 26.6 percent, more than one in four. "
          "And here is what makes it hurt: the customers who leave pay more than the ones who stay, about 74 dollars a month compared with 61. "
          "So we are not just losing our cheapest customers, we are losing some of our best. "
          "The question is, is this random, or is there a pattern we can act on?")
def s2():
    fig, ax = canvas(); head(ax, "More than 1 in 4 customers left,\nand they were the higher-paying ones", 2)
    for x, big, small, c in [(10, "7,032", "customers analysed", INK), (52, "1,869", "customers left", RED), (94, "26.6%", "churn rate", RED)]:
        ax.text(x, 62, big, fontsize=74, fontweight="bold", color=c); ax.text(x + .5, 52, small, fontsize=26, color=MUTE)
    a = fig.add_axes([0.70, 0.30, 0.25, 0.36]); a.set_facecolor(BG)
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    a.spines["bottom"].set_color(GREY); a.set_yticks([]); a.tick_params(axis="x", labelsize=22, length=0)
    bars(a, ["Left", "Stayed"], [74.44, 61.31], [RED, GREY], "${:.0f}", ymax=95)
    a.set_title("Average monthly bill", fontsize=24, color=INK, loc="left"); return fig

@slide(0, "There is a pattern, and it starts with the contract. Customers on a month-to-month plan leave at 42.7 percent. "
          "On a one-year contract, 11 percent leave. On a two-year contract, fewer than 3 in 100 leave. "
          "Think about what that means in plain terms: out of every ten month-to-month customers, about four leave. Same company, same service, completely different outcome. Month-to-month customers are free to walk away at any time, and many do. "
          "And this is the biggest group: more than half of all our customers, 3,875 people, are on month-to-month plans. That is where the risk sits.")
def s3():
    fig, ax = canvas(); head(ax, "Clue 1: Month-to-month customers leave\n15 times more often than two-year customers", 3)
    a = chart_axes(fig)
    bars(a, ["Month-to-month", "One year", "Two year"], [rate("Contract", "Month-to-month"), rate("Contract", "One year"), rate("Contract", "Two year")], [RED, GREY, GREY], ymax=56)
    note(a, f"{cust('Contract','Month-to-month'):,} customers: over half\nof our base is here", (0.28, 40), (1.25, 47)); return fig

@slide(0, "The second clue is time. Of customers in their first year, 47.7 percent left. "
          "By the time a customer has been with us four years, that falls to under 10 percent. "
          "Think of a leaky bucket that leaks the most when it is new. So the first twelve months are the danger zone. If we can get customers through year one, most of them stay. "
          "Customers decide very early whether we are worth keeping.")
def s4():
    fig, ax = canvas(); head(ax, "Clue 2: Nearly half of customers leave in their first year", 4)
    a = chart_axes(fig); L = ["0-12m", "13-24m", "25-48m", "49-72m"]
    bars(a, ["First year", "Year 2", "Years 3-4", "Years 5-6"], [rate("tenure_band", l) for l in L], [RED, GREY, GREY, GREY], ymax=62)
    note(a, "The danger zone", (0.2, 51), (1.4, 55)); return fig

@slide(0, "The third clue is what I call the small things we control. Customers who pay by electronic check, where they have to act every month, "
          "leave at 45 percent. Customers on automatic payment leave at about 16 percent. "
          "And among internet customers, those without tech support leave at 42 percent, compared with 15 percent for those who have it. "
          "Each of these is a choice we can influence. These are not big, expensive changes. A payment setting and a support add-on are things we can offer.")
def s5():
    fig, ax = canvas(); head(ax, "Clue 3: Small, controllable things sit behind high churn", 5)
    a = chart_axes(fig)
    import numpy as np
    x = np.array([0, 1]); w = .34
    pair = [("Electronic check", rate("PaymentMethod", "Electronic check"), "Automatic payment", auto_rate),
            ("No tech support", rate("TechSupport", "No"), "With tech support", rate("TechSupport", "Yes"))]
    for i, (l1, v1, l2, v2) in enumerate(pair):
        for off, v, col, lab in [(-w / 2 - .02, v1, RED, l1), (w / 2 + .02, v2, GREEN, l2)]:
            a.bar(i + off, v, width=w, color=col); a.text(i + off, v + 1, f"{v:.1f}%", ha="center", fontsize=30, fontweight="bold", color=INK)
            a.text(i + off, -5.5, lab, ha="center", fontsize=21, color=INK)
    a.set_xticks([]); a.set_ylim(-9, 64); a.set_xlim(-.6, 1.6); a.spines["bottom"].set_visible(False)
    a.text(0, 58, "How customers pay", ha="center", fontsize=22, color=MUTE); a.text(1, 58, "Support add-on", ha="center", fontsize=22, color=MUTE)
    return fig

@slide(0, f"So what is it worth? If we reduce churn by just five percent, meaning 26.6 percent falls to 25.2, we keep about {A_n} customers. "
          f"At their average bill, that is around {A_rev // 1000} thousand dollars over the next twelve months. "
          f"If we aim higher and cut churn by five full points, the figure rises to about {B_rev // 1000} thousand dollars. "
          "These are estimates, and they assume saved customers keep paying for a year. They are also before the cost of any offers, so the real benefit will be somewhat lower. But even the cautious number is worth testing.")
def s6():
    fig, ax = canvas(); head(ax, f"Cutting churn by 5% would protect about ${A_rev // 1000}k of revenue in a year", 6)
    a = chart_axes(fig)
    bars(a, ["5% fewer leavers\n(26.6% → 25.2%)", "5 points fewer leavers\n(26.6% → 21.6%)"], [A_rev / 1000, B_rev / 1000], [RED, GREY], "${:.0f}k", ymax=380)
    a.tick_params(axis="x", labelsize=22)
    note(a, f"Cautious case: {A_n} customers kept", (0.3, 95), (0.9, 190), BLUE)
    ax.text(7, 86, "Assumes saved customers keep paying for 12 months, before the cost of the offers", fontsize=20, color=MUTE, style="italic"); return fig

@slide(0, "Here is what I recommend. Run a ninety-day pilot aimed at month-to-month customers in their first year. "
          "Offer a discounted one-year plan, a small incentive to switch to automatic payment, and a free trial of tech support. "
          "Why a pilot? Because it lets us measure the real effect before we spend on everyone. Compare them with a similar group that gets nothing. Success means churn in the pilot group ending up clearly below the comparison group. If it does, we roll it out. "
          "The decision I need from you today: approve the pilot.")
def s7():
    fig, ax = canvas(); head(ax, "Recommendation: run a 90-day retention pilot", 7)
    cards = [("1", "Discounted\none-year plan", "for month-to-month customers\nin their first year"), ("2", "Autopay\nincentive", "a small reward for moving\naway from electronic check"),
             ("3", "Free tech-support\ntrial", "the add-on linked to\nmuch lower churn")]
    for i, (n, t, d) in enumerate(cards):
        x = 7 + i * 58
        ax.add_patch(plt.Rectangle((x, 40), 54, 36, facecolor="white", edgecolor=GREY, lw=2))
        ax.text(x + 4, 71, n, fontsize=44, fontweight="bold", color=RED, va="top"); ax.text(x + 14, 70, t, fontsize=24, fontweight="bold", color=INK, va="top")
        ax.text(x + 4, 54, d, fontsize=20, color=MUTE, va="top", linespacing=1.4)
    ax.add_patch(plt.Rectangle((7, 24), 170, 11, facecolor=INK)); ax.text(92, 29.5, "Decision needed today: approve the pilot", fontsize=32, fontweight="bold", color="white", ha="center", va="center")
    return fig

@slide(0, "To recap: customers leave on flexible contracts, in their first year, and where payment and support are not set up well. Those are exactly the places where we can act. One honest caution. This data shows patterns, not proof of cause, and that is exactly why we test first. Thank you. I am happy to take questions.")
def s8():
    fig, ax = canvas("#0f1420")
    ax.text(10, 68, "Test first, then scale.", fontsize=76, fontweight="bold", color="white")
    ax.text(10, 50, "Patterns are not proof of cause: the pilot will tell us what works.", fontsize=30, color="#a9b4cf")
    ax.text(10, 34, "Thank you  ·  Questions?", fontsize=36, color=RED, fontweight="bold")
    ax.add_patch(plt.Rectangle((0, 0), 2.2, 108, color=RED)); return fig

# ---------- durations (about 2.2 words per second, a calm presenting pace) ----------
for s in slides:
    s["words"] = len(s["text"].split()); s["dur"] = round(s["words"] / 2.2, 1)
total = sum(s["dur"] for s in slides)
print(f"words={sum(s['words'] for s in slides)}  duration={total:.0f}s = {int(total//60)}m{int(total%60):02d}s")

# ---------- render slides ----------
for i, s in enumerate(slides, 1):
    fig = s["fn"](); path = f"slides/slide{i}.png"; fig.savefig(path, dpi=100, facecolor=fig.get_facecolor()); plt.close(fig); s["png"] = path

# ---------- captions ----------
def chunks(text, maxw=14):
    out = []
    for sent in re.split(r"(?<=[.?!])\s+", text):
        w = sent.split()
        n = max(1, -(-len(w) // maxw)); size = -(-len(w) // n)
        out += [" ".join(w[k:k + size]) for k in range(0, len(w), size)]
    return out
def ts(t): h, m, sec = int(t // 3600), int(t % 3600 // 60), t % 60; return f"{h:02d}:{m:02d}:{sec:06.3f}".replace(".", ",")
font = ImageFont.truetype(FD + "LiberationSans-Bold.ttf", 40)
t0, srt, frames, k = 0.0, [], [], 1
for i, s in enumerate(slides, 1):
    cs = chunks(s["text"]); tw = sum(len(c.split()) for c in cs)
    for c in cs:
        d = s["dur"] * len(c.split()) / tw
        srt.append(f"{k}\n{ts(t0)} --> {ts(t0 + d)}\n{c}\n"); t0 += d
        im = Image.open(s["png"]).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        dr.rectangle([0, 905, 1920, 1080], fill=(8, 12, 24, 215))
        lines, cur = [], ""
        for w_ in c.split():
            test = (cur + " " + w_).strip()
            if dr.textlength(test, font=font) > 1740: lines.append(cur); cur = w_
            else: cur = test
        lines.append(cur)
        y = 992 - 26 * len(lines)
        for ln in lines: dr.text((960 - dr.textlength(ln, font=font) / 2, y), ln, font=font, fill=(255, 255, 255, 255)); y += 54
        fp = f"frames/f{k:03d}.png"; Image.alpha_composite(im, ov).convert("RGB").save(fp); frames.append((fp, d)); k += 1
open("video/subtitles.srt", "w").write("\n".join(srt))

# ---------- video ----------
with open("frames/list.txt", "w") as f:
    for fp, d in frames: f.write(f"file '{os.path.abspath(fp)}'\nduration {d:.3f}\n")
    f.write(f"file '{os.path.abspath(frames[-1][0])}'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "frames/list.txt", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-c:a", "aac", "-shortest", "video/data_story_draft.mp4"], check=True)

# ---------- script.md ----------
t = 0.0
md = ["# Data story script: \"Why are we losing 1 in 4 customers?\"", "",
      f"**Length:** about {int(total//60)} min {int(total%60):02d} s ({sum(s['words'] for s in slides)} words, about 130 words per minute). **Audience:** leadership team (non-technical). **Decision:** approve a 90-day retention pilot.", "",
      "| # | Time | Slide message | Narration (read this aloud) |", "|---|---|---|---|"]
msgs = ["Hook: 1 in 4 customers leave", "Context: 26.6% churn, and the leavers pay more", "Insight 1: contract type", "Insight 2: the first year",
        "Insight 3: small controllable things", "Resolution: what 5% is worth", "Call to action: 90-day pilot", "Caution + close"]
for i, s in enumerate(slides, 1):
    md.append(f"| {i} | {int(t//60)}:{int(t%60):02d}-{int((t+s['dur'])//60)}:{int((t+s['dur'])%60):02d} | {msgs[i-1]} | {s['text']} |"); t += s["dur"]
md += ["", "## Delivery tips", "- Pause for one second after each number that matters (26.6%, 42.7%, 47.7%).",
       "- Point at the red bar while you say it: one message per chart.", "- Speak to one person, not to the slide. Smile on the first and last sentence.",
       "- Say the numbers the same way every time; do not add new statistics that are not on screen."]
open("script.md", "w").write("\n".join(md) + "\n")
