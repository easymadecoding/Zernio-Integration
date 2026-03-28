import type { Metadata } from "next";
import "./globals.css";
import { Nav } from "@/components/Nav";
import type { Meta } from "@/lib/types";
import { serverApi } from "@/lib/api-server";

export const metadata: Metadata = {
  title: "Zernio Queue",
  description: "Local scheduler for Zernio short-form posts",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  let meta: Meta = {
    zernio_configured: false,
    worker_timezone: "UTC",
    default_platforms: [],
  };
  try {
    meta = await serverApi.meta();
  } catch {
    /* API offline during dev */
  }

  return (
    <html lang="en">
      <body>
        <div className="wrap">
          <Nav meta={meta} />
          {children}
        </div>
      </body>
    </html>
  );
}
