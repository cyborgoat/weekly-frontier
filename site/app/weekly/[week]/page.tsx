import { EditionPage } from "@/components/EditionPage";
import { listEditions, listWeekSlugs } from "@/lib/content";

type PageProps = { params: Promise<{ week: string }> };

export function generateStaticParams() {
  return listWeekSlugs().map((week) => ({ week }));
}

export async function generateMetadata({ params }: PageProps) {
  const { week } = await params;
  return { title: listEditions().find((item) => item.week === week)?.period ?? week };
}

export default async function WeeklyPage({ params }: PageProps) {
  const { week } = await params;
  return <EditionPage week={week} weeks={listEditions()} />;
}
