import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Freshline Ops",
  description: "Orders and WhatsApp conversations for Freshline staff",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
