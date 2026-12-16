"use client";

import { useRouter } from "next/navigation";
import { CalendarDays } from "lucide-react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import type { TopicBriefing } from "@/lib/content";
import type { TopicSlug } from "@/lib/site";

export function WeekPicker({ weeks, current, topic }: {
  weeks: Pick<TopicBriefing, "week" | "period">[];
  current: string;
  topic?: TopicSlug;
}) {
  const router = useRouter();
  const period = weeks.find(({ week }) => week === current)?.period ?? current;
  if (weeks.length < 2) return topic ? <span className="meta-text">{period}</span> : null;

  return (
    <Select value={current} onValueChange={(week) => {
      if (topic) router.push(`/topic/${topic}/${week}/`);
      else router.push(week === weeks[0].week ? "/" : `/weekly/${week}/`);
    }}>
      <SelectTrigger aria-label={topic ? "Reporting week" : "Edition archive"}
        className="min-h-10 border-0 bg-transparent px-0 shadow-none hover:bg-transparent hover:text-brand">
        <CalendarDays aria-hidden="true" className="size-4" />
        <SelectValue>{topic ? period : "Archive"}</SelectValue>
      </SelectTrigger>
      <SelectContent>
        {weeks.map(({ week, period }, index) => (
          <SelectItem key={week} value={week}>
            {period ?? week}{index === 0 ? " · Latest" : ""}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
