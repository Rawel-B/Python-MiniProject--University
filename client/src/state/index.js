import { createSlice } from "@reduxjs/toolkit";

const initialState = {
  mode: "dark",
  userId: null,
};

export const globalSlice = createSlice({
  name: "global",
  initialState,
  reducers: {
    setUserId(state, action) {
      state.userId = action.payload;
    },
    setMode: (state) => {
      state.mode = state.mode === "dark" ? "light" : "dark";
    },
  },
});

export const { setUserId } = globalSlice.actions;
export const { setMode } = globalSlice.actions;

export default globalSlice.reducer;
