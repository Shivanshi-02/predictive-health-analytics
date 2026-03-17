import React from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useNavigate } from "react-router-dom";
import type { PatientFeatures } from "../types";
import { predict } from "../api";

const schema = z.object({
  age: z.coerce.number().min(0).max(120),
  gender: z.enum(["male", "female", "other"]),
  blood_pressure: z.coerce.number().min(50).max(260),
  heart_rate: z.coerce.number().min(30).max(220),
  cholesterol: z.coerce.number().min(50).max(500),
  glucose: z.coerce.number().min(40).max(600),
  bmi: z.coerce.number().min(10).max(80),
  smoking_status: z.string().min(1),
  family_history: z.coerce.boolean(),
  physical_activity: z.string().min(1)
});

type FormValues = z.infer<typeof schema>;

const PredictPage: React.FC = () => {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting }
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      age: 45,
      gender: "male",
      blood_pressure: 130,
      heart_rate: 72,
      cholesterol: 200,
      glucose: 110,
      bmi: 27,
      smoking_status: "never",
      family_history: false,
      physical_activity: "moderate"
    }
  });

  const navigate = useNavigate();
  const [error, setError] = React.useState<string | null>(null);

  const onSubmit = async (values: FormValues) => {
    setError(null);

    try {
      const payload: PatientFeatures = {
        age: values.age,
        gender: values.gender,
        blood_pressure: values.blood_pressure,
        heart_rate: values.heart_rate,
        cholesterol: values.cholesterol,
        glucose: values.glucose,
        bmi: values.bmi,
        smoking_status: values.smoking_status,
        family_history: Boolean(values.family_history),
        physical_activity: values.physical_activity
      };

      const res = await predict(payload);

      // ✅ Store for Result Page
      sessionStorage.setItem("lastPrediction", JSON.stringify(res));

      // 🔥 SAVE TO HISTORY (FIXED)
      const existingHistory = JSON.parse(
        localStorage.getItem("predictionHistory") || "[]"
      );

      const newEntry = {
        id: Date.now().toString(), // unique id
        created_at: new Date().toISOString(),

        diseases: res.predictions,

        // optional UI fields
        age: values.age,
        gender: values.gender,
        bmi: values.bmi,
        bp: values.blood_pressure
      };

      const updatedHistory = [newEntry, ...existingHistory];

      localStorage.setItem(
        "predictionHistory",
        JSON.stringify(updatedHistory)
      );

      navigate("/result");
    } catch (e) {
      setError("Failed to run prediction. Please check your inputs or try again.");
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-xl md:text-2xl font-semibold text-slate-900">
          Patient risk assessment
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Enter key vitals and lifestyle factors to estimate risk for diabetes,
          heart disease, and hypertension.
        </p>
      </div>

      {error && (
        <div className="mb-4 text-sm text-red-600 bg-red-50 border border-red-100 rounded-md px-3 py-2">
          {error}
        </div>
      )}

      <form
        className="bg-white rounded-2xl shadow-sm border border-slate-100 p-4 md:p-6 grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6"
        onSubmit={handleSubmit(onSubmit)}
        noValidate
      >
        {(
          [
            ["age", "Age (years)", "Age of the patient in years."],
            ["blood_pressure", "Blood pressure (mmHg)", "Typical systolic blood pressure value."],
            ["heart_rate", "Heart rate (bpm)", "Resting heart rate per minute."],
            ["cholesterol", "Cholesterol (mg/dL)", "Total cholesterol."],
            ["glucose", "Glucose (mg/dL)", "Fasting blood glucose."],
            ["bmi", "BMI", "Body mass index."]
          ] as const
        ).map(([name, label, hint]) => (
          <div key={name}>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {label}
            </label>
            <input
              type="number"
              step="any"
              {...register(name as keyof FormValues)}
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-400"
            />
            <p className="mt-1 text-[11px] text-slate-400">{hint}</p>

            {errors[name] && (
              <p className="mt-1 text-[11px] text-red-600">
                {errors[name as keyof FormValues]?.message?.toString()}
              </p>
            )}
          </div>
        ))}

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Gender
          </label>
          <select
            {...register("gender")}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          >
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Smoking habit
          </label>
          <select
            {...register("smoking_status")}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          >
            <option value="never">Never</option>
            <option value="former">Former</option>
            <option value="current">Current</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Family history
          </label>
          <select
            {...register("family_history")}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          >
            <option value="false">No</option>
            <option value="true">Yes</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Physical activity
          </label>
          <select
            {...register("physical_activity")}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
          >
            <option value="low">Low</option>
            <option value="moderate">Moderate</option>
            <option value="high">High</option>
          </select>
        </div>

        <div className="md:col-span-2 flex justify-end pt-2">
          <button
            type="submit"
            disabled={isSubmitting}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg"
          >
            {isSubmitting ? "Running..." : "Run Prediction"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default PredictPage;
