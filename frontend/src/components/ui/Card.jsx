export default function Card({ children, className = '' }) {
  return (
    <div
      className={`rounded-2xl border border-white/10 bg-[#191B33] p-5 ${className}`}
    >
      {children}
    </div>
  )
}