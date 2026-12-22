import "@fontsource-variable/inter";
import "@xyflow/react/dist/style.css";
import "./style.css";
export const metadata = { title: "AegisAI · Compliance & Risk Intelligence" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
