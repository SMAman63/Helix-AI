import React, { useEffect } from 'react';

export default function Notification({ message, type = 'success', onClose }) {
  useEffect(() => {
    const t = setTimeout(onClose, 4000);
    return () => clearTimeout(t);
  }, [message]);

  const typeClass = type === 'success' ? 'notification-success'
    : type === 'error' ? 'notification-error'
    : 'notification-info';

  return (
    <div className={`notification ${typeClass}`} onClick={onClose}>
      {message}
    </div>
  );
}
