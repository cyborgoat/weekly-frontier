import { EditionPage } from "@/components/EditionPage";
import { listEditions } from "@/lib/content";

export default function HomePage() {
  const weeks = listEditions();
  if (!weeks.length) return <div className="wide-shell page-spacing">No editions available yet.</div>;
  return <EditionPage week={weeks[0].week} weeks={weeks} />;
}
