import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { StorySource } from "@/components/StorySource";
import { WeekPicker } from "@/components/WeekPicker";
import { coverageLabel, loadWeekEdition, topicHref, type WeekEdition, type TopicBriefing } from "@/lib/content";
import { TOPIC_BLURBS } from "@/lib/site";

function frontPage({ highlights, topics }: WeekEdition) {
  const ai = topics.find(({ topic, stories }) => topic === "ai" && stories.length > 0);
  const url = highlights[0]?.url;
  const leadTopic = ai
    ?? topics.find((topic) => topic.stories.some((story) => story.sourceUrl === url))
    ?? topics.find((topic) => topic.stories.length);
  const lead = ai?.stories[0] ?? leadTopic?.stories.find((story) => story.sourceUrl === url) ?? leadTopic?.stories[0];

  // The feed can feature several stories from one desk. Give every other desk a turn here.
  const seen = new Set([lead?.sourceUrl]);
  const supporting = topics.flatMap((topic) => {
    if (topic === leadTopic) return [];
    const story = topic.stories.find(({ sourceUrl }) => sourceUrl && !seen.has(sourceUrl));
    if (!story) return [];
    seen.add(story.sourceUrl);
    return [{ topic, story }];
  });
  return { leadTopic, lead, supporting };
}

export function EditionPage({ week, weeks }: {
  week: string;
  weeks: Pick<TopicBriefing, "week" | "period">[];
}) {
  const edition = loadWeekEdition(week);
  if (!edition) notFound();
  const { leadTopic, lead, supporting } = frontPage(edition);
  const update = coverageLabel(edition.coverage);

  return (
    <div className="wide-shell pb-16">
      <div className="flex items-center justify-between gap-3 border-b py-2.5">
        <div className="flex flex-wrap items-baseline gap-x-5 gap-y-1">
          <p className="section-kicker text-foreground">{edition.period ?? week}</p>
          {update && <p className="meta-text text-xs">{update}</p>}
        </div>
        <WeekPicker weeks={weeks} current={week} />
      </div>

      <div className="grid gap-9 py-8 md:py-11 lg:grid-cols-[3fr_2fr] lg:gap-12 xl:gap-16">
        {lead && leadTopic ? (
          <article className="min-w-0">
            <Link href={topicHref(leadTopic.topic, week)}
              className="section-kicker inline-flex items-center gap-3 text-brand before:h-0.5 before:w-7 before:bg-current hover:underline">
              {leadTopic.label}
            </Link>
            <h1 className="lead-headline mt-5 mb-5">
              {lead.sourceUrl ? (
                <a className="headline-link" href={lead.sourceUrl} target="_blank" rel="noopener noreferrer">
                  {lead.title}
                </a>
              ) : lead.title}
            </h1>
            <StorySource story={lead} />
            {lead.summary && <p className="reading-copy mt-6 text-foreground/85 lg:text-lg">{lead.summary}</p>}
            <Link href={topicHref(leadTopic.topic, week)}
              className="text-link mt-7 inline-flex items-center gap-2 border-b border-brand pb-1 hover:no-underline hover:text-foreground">
              Read the {leadTopic.label} briefing <ArrowRight className="size-4" aria-hidden="true" />
            </Link>
          </article>
        ) : <h1 className="section-title">No stories yet this week.</h1>}

        {supporting.length > 0 && (
          <section className="min-w-0 border-t pt-6 lg:border-t-0 lg:border-l lg:pt-0 lg:pl-9 xl:pl-12">
            <h2 className="section-kicker mb-1 text-foreground">This week</h2>
            <ol className="divide-y">
              {supporting.map(({ topic, story }, index) => (
                <li key={topic.topic} className="grid grid-cols-[1.5rem_1fr] gap-3 py-4 last:pb-0">
                  <span className="font-mono text-[13px] text-brand" aria-hidden="true">{String(index + 1).padStart(2, "0")}</span>
                  <div>
                    <Link className="section-kicker block w-fit hover:text-brand" href={topicHref(topic.topic, week)}>
                      {topic.label}
                    </Link>
                    <h3 className="mt-1.5 font-serif text-[1.375rem] leading-[1.13] font-medium tracking-[-0.02em]">
                      <Link className="headline-link" href={`${topicHref(topic.topic, week)}#${story.id}`}>{story.title}</Link>
                    </h3>
                  </div>
                </li>
              ))}
            </ol>
          </section>
        )}
      </div>

      <section className="border-t-2 border-foreground">
        <h2 className="section-title py-7">Explore the briefings</h2>
        <ul className="divide-y border-y">
          {edition.topics.map(({ topic, label, stories }) => (
            <li key={topic}>
              <Link href={topicHref(topic, week)}
                className="group grid grid-cols-[1fr_auto_auto] items-center gap-x-4 gap-y-1 py-5 hover:text-brand md:grid-cols-[11rem_7rem_1fr_auto]">
                <h3 className="font-serif text-2xl font-medium tracking-tight">{label}</h3>
                <span className="meta-text">{stories.length} {stories.length === 1 ? "story" : "stories"}</span>
                <span className="col-span-full row-start-2 text-[15px] text-muted-foreground md:col-span-1 md:row-auto">{TOPIC_BLURBS[topic]}</span>
                <ArrowRight className="size-5 text-brand motion-safe:transition-transform motion-safe:group-hover:translate-x-1" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
