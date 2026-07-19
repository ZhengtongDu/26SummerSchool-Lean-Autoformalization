BEGIN {
  waiting = 0
  inside = 0
}

{
  if (!waiting && !inside && $0 == requested_header) {
    waiting = 1
    next
  }

  if (waiting && $0 == requested_fence) {
    waiting = 0
    inside = 1
    next
  }

  if (inside && $0 == "```") {
    exit
  }

  if (inside) {
    print
  }
}
