import rules
from rules import is_staff

rules.add_perm("files.view", is_staff)
rules.add_perm("files.create", is_staff)
rules.add_perm("files.destroy", is_staff)

rules.add_perm("images.view", is_staff)
rules.add_perm("images.create", is_staff)
rules.add_perm("images.destroy", is_staff)

rules.add_perm("videos.view", is_staff)
rules.add_perm("videos.create", is_staff)
rules.add_perm("videos.destroy", is_staff)