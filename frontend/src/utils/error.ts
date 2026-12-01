/**
 * Format a single FastAPI / Pydantic validation error payload or nested value into a plain string.
 */
function formatErrorDetail(detail: unknown): string | null {
  if (detail == null) return null;

  if (typeof detail === 'string') {
    const trimmed = detail.trim();
    return trimmed.length > 0 ? trimmed : null;
  }

  if (Array.isArray(detail)) {
    const messages = detail
      .map((item) => {
        if (typeof item === 'string') return item.trim();
        if (item && typeof item === 'object') {
          const record = item as Record<string, unknown>;
          const rawMsg = typeof record.msg === 'string' ? record.msg.trim() : '';
          if (rawMsg) {
            if (Array.isArray(record.loc) && record.loc.length > 0) {
              const fieldParts = record.loc
                .filter((part) => part !== 'body' && part !== 'query' && part !== 'path')
                .map((part) => String(part).replace(/_/g, ' '));
              if (fieldParts.length > 0) {
                const fieldLabel = fieldParts.join('.');
                const capitalized = fieldLabel.charAt(0).toUpperCase() + fieldLabel.slice(1);
                return `${capitalized}: ${rawMsg}`;
              }
            }
            return rawMsg;
          }
          if (typeof record.message === 'string' && record.message.trim()) {
            return record.message.trim();
          }
        }
        return formatErrorDetail(item);
      })
      .filter((msg): msg is string => Boolean(msg && msg.length > 0));

    return messages.length > 0 ? messages.join('; ') : null;
  }

  if (typeof detail === 'object') {
    const record = detail as Record<string, unknown>;
    if (typeof record.msg === 'string' && record.msg.trim()) return record.msg.trim();
    if (typeof record.message === 'string' && record.message.trim()) return record.message.trim();
    if ('detail' in record) return formatErrorDetail(record.detail);
    try {
      return JSON.stringify(detail);
    } catch {
      return null;
    }
  }

  return String(detail);
}

/**
 * Safely extract a plain string error message from Axios, FastAPI, Pydantic 422 arrays, or unknown errors.
 * Guarantees a string return value so React JSX never receives raw objects/arrays.
 */
export function extractErrorMessage(
  error: unknown,
  fallback = 'An unexpected error occurred. Please try again.'
): string {
  if (!error) return fallback;

  if (typeof error === 'string') {
    const trimmed = error.trim();
    return trimmed || fallback;
  }

  if (typeof error === 'object') {
    const errObj = error as Record<string, any>;

    const responseData = errObj.response?.data;
    if (responseData !== undefined) {
      if (typeof responseData === 'string') {
        const trimmed = responseData.trim();
        if (trimmed) return trimmed;
      } else if (responseData && typeof responseData === 'object') {
        const fromDetail = formatErrorDetail(responseData.detail);
        if (fromDetail) return fromDetail;

        const fromMessage = formatErrorDetail(responseData.message);
        if (fromMessage) return fromMessage;

        const fromError = formatErrorDetail(responseData.error);
        if (fromError) return fromError;
      }
    }

    if (typeof errObj.userMessage === 'string' && errObj.userMessage.trim()) {
      return errObj.userMessage.trim();
    }

    const directDetail = formatErrorDetail(errObj.detail);
    if (directDetail) return directDetail;

    if (typeof errObj.message === 'string' && errObj.message.trim()) {
      return errObj.message.trim();
    }
  }

  return fallback;
}
