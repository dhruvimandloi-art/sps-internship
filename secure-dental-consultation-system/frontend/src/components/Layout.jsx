import Header from "./Header";
import Sidebar from "./Sidebar";

export default function Layout({ children }) {
  return (
    <div className="p-4 md:p-6">
      <div className="flex flex-col md:flex-row gap-4">
        <Sidebar />
        <main className="flex-1 space-y-4">
          <Header />
          {children}
        </main>
      </div>
    </div>
  );
}
