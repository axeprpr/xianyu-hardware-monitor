export default function Footer() {
  return (
    <footer className="border-t border-gray-800 bg-gray-950 py-4 px-6">
      <div className="flex flex-col items-center justify-between gap-2 sm:flex-row">
        <p className="text-xs text-gray-600">
          闲鱼硬件价格监控 &copy; {new Date().getFullYear()} - 数据仅供参考，不构成购买建议
        </p>
        <p className="text-xs text-gray-600">
          Xianyu Hardware Monitor - 数据来源于公开信息，每小时更新
        </p>
      </div>
    </footer>
  );
}
