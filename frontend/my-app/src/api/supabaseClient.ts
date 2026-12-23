import { createClient } from "@supabase/supabase-js";
//This file creates a single pre-configured connection bridge between the React frontend and the supabase backend in the cloud

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabasePublishableKey = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY;

export const supabase = createClient(supabaseUrl, supabasePublishableKey);