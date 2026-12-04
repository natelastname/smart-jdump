;;; smart-jdump.el --- Format JSON with smart-jdump -*- lexical-binding: t; -*-

;; Author: nate
;; Version: 0.1.0
;; Package-Requires: ((emacs "27.1") (transient "0.4.0"))

;;; Commentary:

;; Run smart-jdump interactively on the current buffer or region.

;;; Code:

(require 'subr-x)
(require 'transient)

(defgroup smart-jdump nil
  "Run smart-jdump from Emacs."
  :group 'tools)

(defcustom smart-jdump-program "smart-jdump"
  "Program name for smart-jdump."
  :type 'string
  :group 'smart-jdump)

(transient-define-argument smart-jdump--redact ()
  :description "Redact key"
  :class 'transient-option
  :shortarg "-r"
  :argument "--redact="
  :multi-value 'repeat)

(transient-define-argument smart-jdump--no-compact ()
  :description "Do not compact key"
  :class 'transient-option
  :argument "--no-compact="
  :multi-value 'repeat)

(defun smart-jdump--args ()
  "Return command-line args from current transient."
  (append
   '("--stdin")
   (transient-args 'smart-jdump-menu)))

(defun smart-jdump--replace-region (beg end args)
  "Run smart-jdump on region from BEG to END with ARGS."
  (unless (executable-find smart-jdump-program)
    (user-error "Cannot find %s" smart-jdump-program))
  (let ((output (generate-new-buffer " *smart-jdump output*")))
    (unwind-protect
        (let ((status (apply #'call-process-region
                             beg end smart-jdump-program nil output nil args)))
          (unless (eq status 0)
            (user-error "%s exited with %s. %s"
                        smart-jdump-program status
                        (with-current-buffer output (string-trim (buffer-string)))))
          (atomic-change-group
            (delete-region beg end)
            (goto-char beg)
            (insert-buffer-substring output)))
      (kill-buffer output))))

(defun smart-jdump-region (beg end)
  "Compact JSON in region using smart-jdump."
  (interactive "r")
  (smart-jdump--replace-region
   beg end
   (smart-jdump--args)))

(defun smart-jdump-buffer ()
  "Compact JSON in current buffer using smart-jdump."
  (interactive)
  (smart-jdump--replace-region
   (point-min) (point-max)
   (smart-jdump--args)))

(transient-define-prefix smart-jdump-menu ()
  "Run smart-jdump."
  [["Options"
    ("-m" "Max string length" "--max-string-length=" :reader transient-read-number-N0)
    ("-r" smart-jdump--redact)
    ("-n" smart-jdump--no-compact)]
   ["Run"
    ("r" "Region" smart-jdump-region)
    ("b" "Buffer" smart-jdump-buffer)]])

(provide 'smart-jdump)

;;; smart-jdump.el ends here
