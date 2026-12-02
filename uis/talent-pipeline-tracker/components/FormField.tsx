interface Props {
  label: string;
  name: string;
  value: string;
  error?: string;
  required?: boolean;
  type?: string;
  placeholder?: string;
  list?: string;
  onChange: (name: string, value: string) => void;
}

export default function FormField({ label, name, value, error, required, type = "text", placeholder, list, onChange }: Props) {
  return (
    <label className="flex flex-col gap-1 text-xs font-semibold text-stone-600">
      <span>
        {label}
        {required && <span className="text-red-600"> *</span>}
      </span>
      <input
        name={name}
        type={type}
        value={value}
        list={list}
        placeholder={placeholder}
        aria-invalid={Boolean(error)}
        onChange={(e) => onChange(name, e.target.value)}
        className={`rounded-lg border px-3 py-2 text-sm font-normal ${error ? "border-red-400" : "border-stone-300"}`}
      />
      {error && <span className="font-normal text-red-700">{error}</span>}
    </label>
  );
}
