import Link from "next/link";
import type { Meta } from "@/lib/types";
import styles from "./nav.module.css";

export function Nav({ meta }: { meta: Meta }) {
  return (
    <nav className={styles.nav}>
      <span className={styles.brand}>Zernio Queue</span>
      <Link href="/">Dashboard</Link>
      <Link href="/library">Library</Link>
      <Link href="/scheduler">Scheduler</Link>
      <Link href="/queue">Queue</Link>
      <Link href="/activity">Activity</Link>
      {!meta.zernio_configured && (
        <span className={`${styles.pill} ${styles.pillWarn}`}>Zernio key missing</span>
      )}
    </nav>
  );
}
