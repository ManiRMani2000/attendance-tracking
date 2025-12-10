import React, { useEffect, useState } from "react";
import axios from "../utils/axios"; // your configured axios instance

const CAMERAS = ["cam1", "cam2"];

const ObjectTracking = () => {
  const [logs, setLogs] = useState([]);
  const [processing, setProcessing] = useState({});

  // Fetch detections from backend
  const fetchLogs = async () => {
    try {
      const res = await axios.get("/object_tracking/detections/logs?limit=100");

      // Reverse to show latest first
      const data = res.data.reverse().map((item) => ({
        ...item,
        // Frontend will treat each document as one visit
        timestamp: `${item.in_time} - ${item.out_time || "--"}`,
      }));

      setLogs(data);
    } catch (err) {
      console.error(err);
    }
  };

  // Start camera processing
  const startProcessing = async (cameraId) => {
    try {
      setProcessing((prev) => ({ ...prev, [cameraId]: true }));
      await axios.get(`/object_tracking/process/${cameraId}`);
      console.log(`Processing started for ${cameraId}`);
    } catch (err) {
      console.error(err);
    } finally {
      setProcessing((prev) => ({ ...prev, [cameraId]: false }));
    }
  };

  useEffect(() => {
    fetchLogs();
    const interval = setInterval(fetchLogs, 5000); // refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-6 min-h-screen bg-gray-50">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-semibold text-gray-800">
          Object Tracking Dashboard
        </h2>

        <div className="space-x-3">
          {CAMERAS.map((cam) => (
            <button
              key={cam}
              onClick={() => startProcessing(cam)}
              disabled={processing[cam]}
              className={`px-5 py-2 rounded-lg font-medium shadow-sm transition ${
                processing[cam]
                  ? "bg-gray-400 text-white cursor-not-allowed"
                  : "bg-blue-600 hover:bg-blue-700 text-white"
              }`}
            >
              {processing[cam] ? "Processing..." : `Start ${cam.toUpperCase()}`}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white shadow-lg rounded-xl overflow-hidden border border-gray-200">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gradient-to-r from-blue-50 to-blue-100">
            <tr>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                Camera
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                Object Type
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                Event
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                Timestamp
              </th>
              <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700 uppercase tracking-wider">
                Snapshot
              </th>
            </tr>
          </thead>

          <tbody className="bg-white divide-y divide-gray-200">
            {logs.length > 0 ? (
              logs.map((item, idx) => (
                <tr
                  key={idx}
                  className="hover:bg-blue-50 transition-all duration-200"
                >
                  <td className="px-6 py-4 whitespace-nowrap text-gray-800 font-medium">
                    {item.camera_id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-700 capitalize">
                   {item.person_id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="px-3 py-1 rounded-full text-xs font-semibold bg-gray-100 text-gray-700">
                      Visit
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                    In: {item.in_time} <br /> Out: {item.out_time || "--"}
                  </td>
                  <td className="px-6 py-4 text-center">
                    <img
                      src={`data:image/jpeg;base64,${item.snapshot}`}
                      alt="snapshot"
                      className="w-32 h-20 object-cover rounded-lg shadow border border-gray-200 mx-auto"
                    />
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td
                  colSpan="5"
                  className="text-center py-8 text-gray-500 font-medium"
                >
                  No detections available yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ObjectTracking;
