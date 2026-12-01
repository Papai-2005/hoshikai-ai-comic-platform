export default function Button({
  children,
  variant = 'primary',
  className = '',
  ...props
}) {
  const styles = {
    primary:
      'bg-violet-600 text-white hover:bg-violet-500 shadow-lg shadow-violet-500/20',
    secondary:
      'border border-white/10 bg-white/5 text-gray-200 hover:bg-white/10',
  }

  return (
    <button
      className={`rounded-xl px-5 py-3 text-sm font-medium transition duration-200 ${styles[variant]} ${className}`}
      {...props}
    >
      {children}
    </button>
  )
}