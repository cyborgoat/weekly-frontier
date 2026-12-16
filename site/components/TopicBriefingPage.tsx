import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { WeekPicker } from "@/components/WeekPicker";
import { BriefingStories } from "@/components/BriefingStories";
import { coverageLabel, type TopicBriefing } from "@/lib/content";
import type { TopicSlug } from "@/lib/site";

export function TopicBriefingPage({ topic, briefing, weeks }: {
  topic: TopicSlug;
  briefing: TopicBriefing;
  weeks: Pick<TopicBriefing, "week" | "period">[];
}) {
  const count = briefing.stories.length;
  const update = coverageLabel(briefing.coverage);
  return (
    <article className="magazine-shell page-spacing" id="briefing">
      <Link className="text-link inline-flex items-center gap-2" href={`/weekly/${briefing.week}/`}>
        <ArrowLeft className="size-4" aria-hidden="true" /> Weekly overview
      </Link>
      <div className="mt-5 flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
        <h1 className="page-title">{briefing.label} briefing</h1>
        <WeekPicker current={briefing.week} weeks={weeks} topic={topic} />
      </div>
      <p className="meta-text mt-2">{count} {count === 1 ? "story" : "stories"}{update && ` · ${update}`}</p>
      <BriefingStories stories={briefing.stories} />
    </article>
  );
}
