# Constitution
/speckit.constitution Be precise. Use ViteJS and TailwindCSS for UI. Use Python and FastAPI for Backend. Skip
  sending emails, skip password resets and users management. App should be local-first, no 3rd party services
  integration (if necessary - ask). Care about UX. Keep code simple. For database it is ok to use sqlite for now, but
  later - use PostgreSQL. For all calculations - write tests. We don't need to deploy this app, it is local-first.



Be precise. Use ViteJS and TailwindCSS for UI. Use Python and FastAPI for Backend. Skip
  sending emails, skip password resets and users management. App should be local-first, no 3rd party services
  integration (if necessary - ask). Care about UX. Keep code simple. For database it is ok to use sqlite for now, but
  later - use PostgreSQL. For all calculations - write tests. We don't need to deploy this app, it is local-first.

# SPEC
/speckit.specify See @docs/INITIAL_REQUIREMENTS.md 

# SPEC - EDGE CASES

- What happens when a user enters a fill-up with a date that falls between two existing entries? System must re-order chronologically and recalculate distances and metrics for the affected sequence.


- What happens when a user has only one fill-up for a vehicle? No metrics can be calculated (no previous entry to compare against); the entry serves as the baseline only.

- What happens when a user deletes a fill-up that is between two other entries? The system must recalculate the distance between the remaining adjacent entries.

- What happens when a user switches unit preferences while viewing a chart or dashboard? All displayed values and labels must update immediately to reflect the new unit system.

- What happens when a user tries to add a fill-up with an odometer reading exactly equal to the previous entry? System should reject this as invalid (distance would be zero, making consumption calculations impossible or misleading). Yeah

- What happens when a user has fill-ups from multiple years and selects "year-to-date"? System should show data from January 1 of the current year to today only. make a sane assumption

- What happens when a user enters a very high odometer reading (e.g., 999999 km)? System should accept valid high values but may want to warn if the distance since last fill-up is unusually large (e.g., >2000 km) to catch potential data entry errors. Let's say we can support any value up to billions

- What happens when currency conversion rates change? Not applicable for MVP—users enter amounts in their chosen currency; no live conversion is performed. Assume for MVP that we will work with USD only.

- What happens when a user tries to sign up with an email that already exists? System should display a clear error message indicating the email is already registered and offer a link to sign in or reset password. Say that it is taken already
- What happens when session expires while user is filling out a form? System should either persist form data and redirect to sign-in, or display a clear message about session expiration. It is ok to discard the data, don't overcomplicate it.