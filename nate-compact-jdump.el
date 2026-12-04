;;; nate-compact-json.el --- format json -*- lexical-binding: t; -*-

;; Author: nate
;; Created: 2026-06-28
;; Version: 0.1.0
;; Package-Requires: ((emacs "27.1"))

;;; Code:

;;; nate-compact-jdump.el --- Transient wrapper for nate_compact_jdump -*- lexical-binding: t; -*-

(require 'transient)

(defgroup nate-compact-jdump nil
  "Run nate_compact_jdump from Emacs."
  :group 'tools)

(defcustom nate-compact-jdump-program "nate_compact_jdump"
  "Program name for nate_compact_jdump."
  :type 'string)

(transient-define-argument nate-compact-jdump--redact ()
  :description "Redact key"
  :class 'transient-option
  :shortarg "-r"
  :argument "--redact="
  :multi-value t
  :reader #'read-string)

(transient-define-argument nate-compact-jdump--no-compact ()
  :description "Do not compact key"
  :class 'transient-option
  :argument "--no-compact="
  :multi-value t
  :reader #'read-string)

(defun nate-compact-jdump--args ()
  "Return command-line args from current transient."
  (append
   '("--stdin")
   (transient-args 'nate-compact-jdump-menu)))

(defun nate-compact-jdump--replace-region (beg end args)
  "Run nate_compact_jdump on region from BEG to END with ARGS."
  (unless (executable-find nate-compact-jdump-program)
    (user-error "Cannot find %s" nate-compact-jdump-program))
  (let ((input (buffer-substring-no-properties beg end)))
    (delete-region beg end)
    (let ((exit-code
           (apply #'call-process-region
                  input nil
                  nate-compact-jdump-program
                  nil t nil
                  args)))
      (unless (zerop exit-code)
        (user-error "%s failed with exit code %s"
                    nate-compact-jdump-program exit-code)))))

(defun nate-compact-jdump-region (beg end)
  "Compact JSON in region using nate_compact_jdump."
  (interactive "r")
  (nate-compact-jdump--replace-region
   beg end
   (or (nate-compact-jdump--args) '("--stdin"))))

(defun nate-compact-jdump-buffer ()
  "Compact JSON in current buffer using nate_compact_jdump."
  (interactive)
  (nate-compact-jdump--replace-region
   (point-min) (point-max)
   (or (nate-compact-jdump--args) '("--stdin"))))

(transient-define-prefix nate-compact-jdump-menu ()
  "Run nate_compact_jdump."
  [["Options"
    ("-m" "Max string length" "--max-string-length=" :reader transient-read-number-N+)
    ("-r" nate-compact-jdump--redact)
    ("-n" nate-compact-jdump--no-compact)]
   ["Run"
    ("r" "Region" nate-compact-jdump-region)
    ("b" "Buffer" nate-compact-jdump-buffer)]])

(provide 'nate-compact-json)

;;; nate-compact-json.el ends here
